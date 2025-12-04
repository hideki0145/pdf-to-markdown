# pdf-to-markdown

PDF を Markdown に一括変換する Python スクリプト / ライブラリです。`input_pdfs/` の PDF を読み取り、`output_markdowns/` に対応する `.md` を出力します。Docling で全体を一括変換し、ヘッダー / フッター（繰り返し行）を除去したうえで、番号付きセクションらしき行を `#` / `##` などの見出しに昇格させます。

## 前提

- Python 3.13 以降を想定
- 依存ライブラリ： `docling`

### インストール（推奨）

プロジェクトをインストールすると `python -m pdf_to_markdown` や `pdf2md` がそのまま使えます。

```sh
pip install -e .
```

### インストールせずに動かす場合

`PYTHONPATH` に `src` を追加して実行します。

```sh
PYTHONPATH=src python -m pdf_to_markdown
```

## 使い方（CLI）

1. 変換したい PDF をプロジェクト直下の `input_pdfs/` に置く（サブディレクトリは対象外）。
2. コマンドを実行：

   ```sh
   python -m pdf_to_markdown
   ```

   - 入力ディレクトリを変える場合：

     ```sh
     python -m pdf_to_markdown -i my_pdfs
     ```

   - 出力ディレクトリを変える場合：

     ```sh
     python -m pdf_to_markdown -o converted_md
     ```

   - 既存 `.md` を上書きしたくない場合：

     ```sh
     python -m pdf_to_markdown --no-overwrite
     ```

### 期待される出力

- `input_pdfs/example.pdf` → `output_markdowns/example.md`
- Markdown には PDF から抽出したテキストが続きます（画像は無視、ヘッダー/フッターは簡易除去し、番号付きセクションは見出しに昇格）。

## 使い方（Python ライブラリ）

```python
from pathlib import Path
from pdf_to_markdown import convert_pdf_to_markdown

convert_pdf_to_markdown(
    Path("input_pdfs/example.pdf"),
    Path("output_markdowns/example.md"),
)
```

## メモ

- 入力ディレクトリが存在しない場合や PDF が見つからない場合はエラー終了します。
- サポート対象はテキスト抽出のみです。画像埋め込みは無視されます。
- Docling を利用して変換します（未導入の場合は ImportError になります）。

## Copyright

(c) 2025 Hideki Miyamoto
