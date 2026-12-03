# gpt-image-cli

OpenAI Image API を使った汎用画像生成 CLI ツール。

- テキストのみで生成（`images.generate`）
- 参照画像つき生成・編集（`images.edit`、単体ファイル / ディレクトリ複数枚）
- 保存先のファイル名・ディレクトリを柔軟に指定可能
- モデル名・サイズ・画質などを CLI オプションで切り替え可能
- API トークンは環境変数 `OPENAI_API_KEY` から取得（未設定でエラー終了）

## セットアップ

```bash
git clone https://github.com/obashun22/gpt-image-cli.git
cd gpt-image-cli
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

API キーを環境変数に設定：

```bash
export OPENAI_API_KEY=sk-...
```

### alias としてコマンド化（任意）

`~/.zshrc` などに以下を追加すると `gpt-image-cli` でどこからでも呼べます。

```bash
alias gpt-image-cli="$HOME/path/to/gpt-image-cli/.venv/bin/python3 $HOME/path/to/gpt-image-cli/gpt_image_cli.py"
```

## 使い方

### 基本

```bash
python3 gpt_image_cli.py -p "<プロンプト>" [オプション...]
```

### オプション一覧

| オプション | 説明 | デフォルト |
| --- | --- | --- |
| `-p`, `--prompt` | 生成プロンプト（必須） | — |
| `-i`, `--input` | 参照画像のファイルまたはディレクトリ。省略時はテキストのみで生成 | なし |
| `-o`, `--output` | 保存先のファイルパスまたはディレクトリ | カレントディレクトリ |
| `-m`, `--model` | モデル名 | `gpt-image-2.6-sunburst` |
| `-n`, `--n` | 生成枚数 | `1` |
| `-s`, `--size` | 画像サイズ（例: `1024x1024`, `1024x1536`, `1536x1024`, `auto`） | `auto` |
| `-q`, `--quality` | 画質（`auto`, `low`, `medium`, `high`） | `auto` |
| `--background` | 背景指定（`transparent`, `opaque`, `auto`） | モデル既定 |

### `--input` の挙動

| 指定 | 動作 |
| --- | --- |
| 省略 | `images.generate`（テキストのみで生成） |
| ファイル | そのファイルを参照画像として `images.edit` |
| ディレクトリ | 配下の画像（`.png`, `.jpg`, `.jpeg`, `.webp`, `.gif`）すべてを参照画像として `images.edit` |

### `--output` の挙動

| 指定 | 動作 |
| --- | --- |
| 省略 | カレントディレクトリに `generated_<timestamp>.png` で保存 |
| ディレクトリ | そのディレクトリ配下に `generated_<timestamp>.png` で保存（複数枚なら連番付き） |
| 拡張子付きファイルパス | そのファイル名で保存（複数枚なら `name_1.ext`, `name_2.ext` ...） |

## 例

### テキストのみで生成

```bash
python3 gpt_image_cli.py \
  -p "シマエナガがコーヒーを飲んでいる、淡い水彩タッチ" \
  -o ./out
```

### 単体画像を参照して生成

```bash
python3 gpt_image_cli.py \
  -p "同じキャラのまま猫耳をつけて、背景は透過" \
  -i ./ref.png \
  -o ./out/cat.png \
  --background transparent
```

### ディレクトリ内の複数画像を参照

```bash
python3 gpt_image_cli.py \
  -p "全員にサンタ帽をかぶせて、年賀状風に" \
  -i ./refs \
  -o ./out \
  -n 4
```

### モデルとサイズを指定

```bash
python3 gpt_image_cli.py \
  -p "猫の宇宙飛行士" \
  -m gpt-image-2.6-flare \
  -s 1024x1536 \
  -q high \
  -o ./out/cat_astronaut.png
```

## 注意

- デフォルトモデルは `gpt-image-2.6-sunburst`（精密・やや遅め）です。速さを優先するなら `-m gpt-image-2.6-flare`、旧モデルを使うなら `-m gpt-image-2` などに切り替えてください。
- `gpt-image-2.6-sunburst` は `--background transparent` に対応しています（`gpt-image-2` は非対応でエラーになります）。
- `--background transparent` を使う場合、PNG / WEBP など透過対応フォーマットでの保存を推奨します。
- API 利用料金は OpenAI のレート（モデル / サイズ / 画質に依存）で課金されます。
- サイズは 16 の倍数、最大 3840px までを推奨。アスペクト比は 3:1 以下。

## License

[MIT](./LICENSE)
