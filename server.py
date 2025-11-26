import json
import os
import asyncio
from typing import Any

from mcp.server import Server
from mcp.server.models import InitializationOptions
import mcp.types as types

try:
    from fastapi import FastAPI, Request
    from fastapi.responses import StreamingResponse
    from fastapi.middleware.cors import CORSMiddleware
    import uvicorn
    HAS_HTTP = True
except ImportError:
    HAS_HTTP = False

# Database file path
DB_FILE = "todos.json"

def load_todos():
    if not os.path.exists(DB_FILE):
        return []
    try:
        with open(DB_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError:
        return []

def save_todos(todos):
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(todos, f, indent=2, ensure_ascii=False)

# Create MCP server
server = Server("todo-server")

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="list_todos",
            description="登録されている全てのTODOリストを取得します。",
            inputSchema={
                "type": "object",
                "properties": {},
            },
        ),
        types.Tool(
            name="add_todo",
            description="新しいTODOを追加します。",
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "TODOのタイトル"},
                    "description": {"type": "string", "description": "TODOの詳細説明(任意)"},
                },
                "required": ["title"],
            },
        ),
        types.Tool(
            name="update_todo",
            description="既存のTODOを更新します。",
            inputSchema={
                "type": "object",
                "properties": {
                    "id": {"type": "integer", "description": "更新するTODOのID"},
                    "title": {"type": "string", "description": "新しいタイトル(変更しない場合は省略)"},
                    "description": {"type": "string", "description": "新しい詳細説明(変更しない場合は省略)"},
                    "status": {"type": "string", "enum": ["pending", "completed"], "description": "新しいステータス(pending または completed)"},
                },
                "required": ["id"],
            },
        ),
        types.Tool(
            name="delete_todo",
            description="TODOを削除します。",
            inputSchema={
                "type": "object",
                "properties": {
                    "id": {"type": "integer", "description": "削除するTODOのID"},
                },
                "required": ["id"],
            },
        ),
    ]

@server.call_tool()
async def handle_call_tool(name: str, arguments: dict | None) -> list[types.TextContent | types.ImageContent | types.EmbeddedResource]:
    if arguments is None:
        arguments = {}

    todos = load_todos()

    if name == "list_todos":
        return [types.TextContent(type="text", text=json.dumps(todos, indent=2, ensure_ascii=False))]

    elif name == "add_todo":
        title = arguments.get("title")
        description = arguments.get("description", "")

        new_id = 1
        if todos:
            new_id = max(t["id"] for t in todos) + 1

        new_todo = {
            "id": new_id,
            "title": title,
            "description": description,
            "status": "pending"
        }
        todos.append(new_todo)
        save_todos(todos)
        return [types.TextContent(type="text", text=f"TODOを追加しました: {title} (ID: {new_id})")]

    elif name == "update_todo":
        todo_id = arguments.get("id")
        title = arguments.get("title")
        description = arguments.get("description")
        status = arguments.get("status")

        found = False
        for todo in todos:
            if todo["id"] == todo_id:
                if title is not None:
                    todo["title"] = title
                if description is not None:
                    todo["description"] = description
                if status is not None:
                    todo["status"] = status
                found = True
                break

        if found:
            save_todos(todos)
            return [types.TextContent(type="text", text=f"TODO (ID: {todo_id}) を更新しました。")]
        else:
            return [types.TextContent(type="text", text=f"エラー: ID {todo_id} のTODOが見つかりません。")]

    elif name == "delete_todo":
        todo_id = arguments.get("id")
        initial_len = len(todos)
        todos = [t for t in todos if t["id"] != todo_id]

        if len(todos) < initial_len:
            save_todos(todos)
            return [types.TextContent(type="text", text=f"TODO (ID: {todo_id}) を削除しました。")]
        else:
            return [types.TextContent(type="text", text=f"エラー: ID {todo_id} のTODOが見つかりません。")]

    else:
        raise ValueError(f"Unknown tool: {name}")

# HTTP Server (for Copilot Studio)
if HAS_HTTP:
    app = FastAPI(title="TODO MCP Server")
    
    # Enable CORS for Copilot Studio
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    @app.post("/mcp")
    async def handle_mcp_http(request: Request):
        """Handle MCP HTTP Streamable requests"""
        try:
            # Get JSON-RPC request
            body = await request.json()
            
            # Handle initialize request
            if body.get("method") == "initialize":
                return {
                    "jsonrpc": "2.0",
                    "id": body.get("id"),
                    "result": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {
                            "tools": {}
                        },
                        "serverInfo": {
                            "name": "todo-server",
                            "version": "1.0.0"
                        }
                    }
                }
            
            # Handle tools/list request
            elif body.get("method") == "tools/list":
                tools = await handle_list_tools()
                return {
                    "jsonrpc": "2.0",
                    "id": body.get("id"),
                    "result": {
                        "tools": [
                            {
                                "name": tool.name,
                                "description": tool.description,
                                "inputSchema": tool.inputSchema
                            }
                            for tool in tools
                        ]
                    }
                }
            
            # Handle tools/call request
            elif body.get("method") == "tools/call":
                params = body.get("params", {})
                tool_name = params.get("name")
                arguments = params.get("arguments", {})
                
                result = await handle_call_tool(tool_name, arguments)
                
                return {
                    "jsonrpc": "2.0",
                    "id": body.get("id"),
                    "result": {
                        "content": [
                            {
                                "type": content.type,
                                "text": content.text
                            }
                            for content in result
                        ]
                    }
                }
            
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": body.get("id"),
                    "error": {
                        "code": -32601,
                        "message": f"Method not found: {body.get('method')}"
                    }
                }
                
        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "id": body.get("id") if "id" in body else None,
                "error": {
                    "code": -32603,
                    "message": str(e)
                }
            }
    
    @app.get("/")
    async def root():
        return {"message": "TODO MCP Server (HTTP)", "endpoint": "/mcp"}


# Main entry point
def main():
    """Main entry point - supports both stdio and HTTP"""
    import sys
    
    # Check if running as HTTP server
    if len(sys.argv) > 1 and sys.argv[1] == "--http":
        if not HAS_HTTP:
            print("Error: FastAPI not installed. Run: pip install fastapi uvicorn", file=sys.stderr)
            sys.exit(1)
        
        port = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
        print(f"Starting HTTP server on port {port}...", file=sys.stderr)
        uvicorn.run(app, host="0.0.0.0", port=port)
    else:
        # Run as stdio server (for GitHub Copilot)
        async def run_stdio():
            from mcp.server.stdio import stdio_server
            async with stdio_server() as (read_stream, write_stream):
                await server.run(
                    read_stream,
                    write_stream,
                    InitializationOptions(
                        server_name="todo-server",
                        server_version="1.0.0",
                        capabilities=server.get_capabilities(
                            notification_options=None,
                            experimental_capabilities={},
                        ),
                    ),
                )
        asyncio.run(run_stdio())

if __name__ == "__main__":
    main()
