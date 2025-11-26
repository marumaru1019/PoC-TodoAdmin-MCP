#!/usr/bin/env python3
"""
MCP Server Test Script
ローカルでMCPサーバーの動作をテストするスクリプト
"""

import requests
import json

BASE_URL = "http://localhost:3000/mcp"

def test_initialize():
    """初期化リクエストのテスト"""
    print("\n=== Test 1: Initialize ===")
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {
                "name": "test-client",
                "version": "1.0"
            }
        }
    }
    
    response = requests.post(BASE_URL, json=payload)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    return response.status_code == 200

def test_list_tools():
    """ツール一覧取得のテスト"""
    print("\n=== Test 2: List Tools ===")
    payload = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list",
        "params": {}
    }
    
    response = requests.post(BASE_URL, json=payload)
    print(f"Status: {response.status_code}")
    result = response.json()
    
    if "result" in result and "tools" in result["result"]:
        tools = result["result"]["tools"]
        print(f"利用可能なツール数: {len(tools)}")
        for tool in tools:
            print(f"  - {tool['name']}: {tool['description']}")
    else:
        print(f"Response: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    return response.status_code == 200

def test_add_todo():
    """TODO追加のテスト"""
    print("\n=== Test 3: Add TODO ===")
    payload = {
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {
            "name": "add_todo",
            "arguments": {
                "title": "買い物に行く",
                "description": "牛乳と卵を購入"
            }
        }
    }
    
    response = requests.post(BASE_URL, json=payload)
    print(f"Status: {response.status_code}")
    result = response.json()
    
    if "result" in result:
        content = result["result"].get("content", [])
        for item in content:
            if item.get("type") == "text":
                print(f"結果: {item.get('text')}")
    else:
        print(f"Response: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    return response.status_code == 200

def test_list_todos():
    """TODO一覧取得のテスト"""
    print("\n=== Test 4: List TODOs ===")
    payload = {
        "jsonrpc": "2.0",
        "id": 4,
        "method": "tools/call",
        "params": {
            "name": "list_todos",
            "arguments": {}
        }
    }
    
    response = requests.post(BASE_URL, json=payload)
    print(f"Status: {response.status_code}")
    result = response.json()
    
    if "result" in result:
        content = result["result"].get("content", [])
        for item in content:
            if item.get("type") == "text":
                todos = json.loads(item.get('text', '[]'))
                print(f"TODO数: {len(todos)}")
                for todo in todos:
                    print(f"  [ID:{todo['id']}] {todo['title']} - {todo['status']}")
                    if todo.get('description'):
                        print(f"    詳細: {todo['description']}")
    else:
        print(f"Response: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    return response.status_code == 200

def test_update_todo():
    """TODO更新のテスト"""
    print("\n=== Test 5: Update TODO ===")
    payload = {
        "jsonrpc": "2.0",
        "id": 5,
        "method": "tools/call",
        "params": {
            "name": "update_todo",
            "arguments": {
                "id": 1,
                "status": "completed"
            }
        }
    }
    
    response = requests.post(BASE_URL, json=payload)
    print(f"Status: {response.status_code}")
    result = response.json()
    
    if "result" in result:
        content = result["result"].get("content", [])
        for item in content:
            if item.get("type") == "text":
                print(f"結果: {item.get('text')}")
    else:
        print(f"Response: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    return response.status_code == 200

def test_delete_todo():
    """TODO削除のテスト"""
    print("\n=== Test 6: Delete TODO ===")
    payload = {
        "jsonrpc": "2.0",
        "id": 6,
        "method": "tools/call",
        "params": {
            "name": "delete_todo",
            "arguments": {
                "id": 1
            }
        }
    }
    
    response = requests.post(BASE_URL, json=payload)
    print(f"Status: {response.status_code}")
    result = response.json()
    
    if "result" in result:
        content = result["result"].get("content", [])
        for item in content:
            if item.get("type") == "text":
                print(f"結果: {item.get('text')}")
    else:
        print(f"Response: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    return response.status_code == 200

def main():
    """全テストを実行"""
    print("=" * 50)
    print("MCP Server Test Suite")
    print(f"Target: {BASE_URL}")
    print("=" * 50)
    
    tests = [
        ("Initialize", test_initialize),
        ("List Tools", test_list_tools),
        ("Add TODO", test_add_todo),
        ("List TODOs", test_list_todos),
        ("Update TODO", test_update_todo),
        ("Delete TODO", test_delete_todo),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            success = test_func()
            results.append((name, success))
        except Exception as e:
            print(f"\n❌ Error in {name}: {e}")
            results.append((name, False))
    
    # サマリ表示
    print("\n" + "=" * 50)
    print("Test Summary")
    print("=" * 50)
    for name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {name}")
    
    total = len(results)
    passed = sum(1 for _, success in results if success)
    print(f"\nTotal: {passed}/{total} tests passed")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: サーバーに接続できません")
        print("以下を確認してください:")
        print("1. サーバーが起動しているか: python3 server.py --http 3000")
        print("2. ポート3000が使用可能か")
