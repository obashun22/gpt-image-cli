#!/usr/bin/env python3
"""OpenAI Image API を使った汎用画像生成 CLI ツール。"""

from __future__ import annotations

import argparse
import base64
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}


def collect_input_images(input_path: Path) -> list[Path]:
    if input_path.is_file():
        return [input_path]
    if input_path.is_dir():
        files = sorted(
            p for p in input_path.iterdir()
            if p.is_file() and p.suffix.lower() in IMAGE_EXTS
        )
        if not files:
            sys.exit(f"参照画像が見つかりません: {input_path}")
        return files
    sys.exit(f"参照画像のパスが存在しません: {input_path}")


def resolve_output_paths(output: Optional[Path], n: int) -> list[Path]:
    """`--output` の指定から、最終的に書き出す n 枚分のパスを決める。"""
    if output is None:
        output = Path.cwd()

    is_file_target = output.suffix.lower() in IMAGE_EXTS

    if is_file_target:
        output.parent.mkdir(parents=True, exist_ok=True)
        if n == 1:
            return [output]
        stem, suffix = output.stem, output.suffix
        parent = output.parent
        return [parent / f"{stem}_{i + 1}{suffix}" for i in range(n)]

    output.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    if n == 1:
        return [output / f"generated_{ts}.png"]
    return [output / f"generated_{ts}_{i + 1}.png" for i in range(n)]


def write_image(item, dest: Path) -> None:
    if getattr(item, "b64_json", None):
        dest.write_bytes(base64.b64decode(item.b64_json))
        return
    if getattr(item, "url", None):
        import urllib.request

        with urllib.request.urlopen(item.url) as resp:
            dest.write_bytes(resp.read())
        return
    sys.exit(f"レスポンスに画像データが含まれていません: {dest}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="OpenAI Image API を用いた汎用画像生成 CLI",
    )
    parser.add_argument("-p", "--prompt", required=True, help="生成プロンプト")
    parser.add_argument(
        "-i", "--input", type=Path, default=None,
        help="参照画像のファイルまたはディレクトリ（省略時はテキストのみで生成）",
    )
    parser.add_argument(
        "-o", "--output", type=Path, default=None,
        help="保存先（ファイルパスまたはディレクトリ）。省略時はカレントディレクトリ",
    )
    parser.add_argument(
        "-m", "--model", default="gpt-image-2.6-sunburst",
        help="モデル名（デフォルト: gpt-image-2.6-sunburst）",
    )
    parser.add_argument(
        "-n", "--n", type=int, default=1, help="生成枚数（デフォルト: 1）",
    )
    parser.add_argument(
        "-s", "--size", default="auto",
        help="画像サイズ（例: 1024x1024, 1024x1536, 1536x1024, auto）",
    )
    parser.add_argument(
        "-q", "--quality", default="auto",
        help="画質（auto, low, medium, high）",
    )
    parser.add_argument(
        "--background", default=None,
        help="背景指定（transparent / opaque / auto）。省略時はモデル既定",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        sys.exit(
            "環境変数 OPENAI_API_KEY が設定されていません。"
            " export OPENAI_API_KEY=... を実行してから再度お試しください。"
        )

    try:
        from openai import OpenAI
    except ImportError:
        sys.exit(
            "openai パッケージが見つかりません。"
            " `pip install -r requirements.txt` を実行してください。"
        )

    client = OpenAI(api_key=api_key)

    kwargs = {
        "model": args.model,
        "prompt": args.prompt,
        "n": args.n,
        "size": args.size,
        "quality": args.quality,
    }
    if args.background is not None:
        kwargs["background"] = args.background

    file_handles: list = []
    try:
        if args.input is not None:
            input_paths = collect_input_images(args.input)
            print(f"参照画像: {len(input_paths)} 枚")
            file_handles = [open(p, "rb") for p in input_paths]
            kwargs["image"] = (
                file_handles[0] if len(file_handles) == 1 else file_handles
            )
            print(f"モデル {args.model} で images.edit を呼び出します...")
            result = client.images.edit(**kwargs)
        else:
            print(f"モデル {args.model} で images.generate を呼び出します...")
            result = client.images.generate(**kwargs)
    finally:
        for f in file_handles:
            f.close()

    output_paths = resolve_output_paths(args.output, args.n)
    if len(output_paths) != len(result.data):
        print(
            f"警告: 期待枚数 {len(output_paths)} とレスポンス枚数 "
            f"{len(result.data)} が一致しません。"
        )

    for path, item in zip(output_paths, result.data):
        write_image(item, path)
        print(f"保存しました: {path}")


if __name__ == "__main__":
    main()
