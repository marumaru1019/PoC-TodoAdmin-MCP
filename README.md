# TODO管理MCPサーバー

このプロジェクトは、Model Context Protocol (MCP) を使用したTODO管理サーバーです。
**Copilot Studio** (HTTP transport) と **GitHub Copilot** (stdio transport) の両方に対応しています。

## 特徴

- ✅ **Copilot Studio対応**: HTTP (Streamable) transportをサポート
- ✅ **GitHub Copilot対応**: stdio transportをサポート
- 🗂️ JSONファイルベースの永続化ストレージ
- 🛠️ 4つのTODO操作ツール (list/add/update/delete)

## セットアップ

### 1. 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 2. サーバーの起動

#### Copilot Studio用 (HTTPサーバー)

```bash
python3 server.py --http 3000
```

サーバーは `http://localhost:3000/mcp` でリクエストを受け付けます。

#### GitHub Copilot用 (stdioサーバー)

```bash
python3 server.py
```

または `.vscode/mcp.json` で設定:

```json
{
  "servers": {
    "todo-server": {
      "command": "python3",
      "args": ["${workspaceFolder}/server.py"]
    }
  }
}
```

## 利用可能なツール

### 1. list_todos
登録されている全てのTODOリストを取得します。

**入力**: なし

**出力例**:
```json
[
  {
    "id": 1,
    "title": "買い物に行く",
    "description": "牛乳と卵を買う",
    "status": "pending"
  }
]
```

### 2. add_todo
新しいTODOを追加します。

**入力**:
- `title` (必須): TODOのタイトル
- `description` (任意): TODOの詳細説明

**出力**: 追加完了メッセージとID

### 3. update_todo
既存のTODOを更新します。

**入力**:
- `id` (必須): 更新するTODOのID
- `title` (任意): 新しいタイトル
- `description` (任意): 新しい詳細説明
- `status` (任意): "pending" または "completed"

**出力**: 更新完了メッセージ

### 4. delete_todo
TODOを削除します。

**入力**:
- `id` (必須): 削除するTODOのID

**出力**: 削除完了メッセージ

## Copilot Studioでの使用方法

### 1. HTTPサーバーを起動

```bash
python3 server.py --http 3000
```

### 2. VS Codeでポートフォワーディングを設定

1. VS Codeの「ポート」タブを開く
2. ポート3000を転送
3. 公開URLをコピー (例: `https://xxx.devtunnels.ms/`)

### 3. Copilot Studioでツールを登録

1. エージェントの「ツール」タブを開く
2. 「ツールを追加」→「新しいツール」→「MCP ツール」
3. 以下を入力:
   - **名前**: TODO管理サーバー
   - **説明**: TODOの作成、取得、更新、削除を行うツール
   - **URL**: `https://xxx.devtunnels.ms/mcp` (ポートフォワーディングのURL + `/mcp`)
4. 「接続をテスト」をクリック
5. ツールが表示されたら「追加」をクリック

### 4. エージェントで使用

エージェントとの会話で、以下のようなメッセージを送信:

```
TODOリストを表示して
```

```
「買い物に行く」というTODOを追加して
```

## GitHub Copilotでの使用方法

`.vscode/mcp.json` が設定済みの場合、VS CodeのGitHub Copilot エージェントモードで自動的に利用できます。

**使用例**:

```
@workspace 現在のTODOリストを確認して
```

```
@workspace 新しいTODOを追加: ドキュメント作成
```

## データの保存

TODOデータは `todos.json` ファイルに保存されます。初回起動時に自動的に作成されます。

## トラブルシューティング

### Copilot Studioで「接続できません」エラー

- HTTPサーバーが起動していることを確認: `curl http://localhost:3000/`
- VS Codeのポートフォワーディングが有効であることを確認
- URLに `/mcp` が含まれていることを確認

### GitHub Copilotでツールが表示されない

- `.vscode/mcp.json` のパスが正しいことを確認
- VS Codeを再起動
- Python 3.11以上がインストールされていることを確認

## ライセンス

MIT
