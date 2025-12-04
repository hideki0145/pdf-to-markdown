"""Command line interface for pdf_to_markdown."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from .converter import convert_pdf_to_markdown


def _parse_args(argv: Sequence[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Convert PDFs in bulk to Markdown.")
    parser.add_argument(
        "-i",
        "--input-dir",
        type=Path,
        default=Path("input_pdfs"),
        help="Directory containing PDF files (default: input_pdfs)",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=Path("output_markdowns"),
        help="Directory to write Markdown files (default: output_markdowns)",
    )
    parser.add_argument(
        "--overwrite",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Overwrite existing Markdown files (default: True). Use --no-overwrite to skip existing files.",
    )
    return parser.parse_args(argv)


def _list_pdfs(input_dir: Path) -> list[Path]:
    if not input_dir.exists():
        raise FileNotFoundError(f"Input directory not found: {input_dir}")
    if not input_dir.is_dir():
        raise NotADirectoryError(f"Input path is not a directory: {input_dir}")
    return sorted(path for path in input_dir.iterdir() if path.is_file() and path.suffix.lower() == ".pdf")


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point."""
    args = _parse_args(argv)
    input_dir: Path = args.input_dir
    output_dir: Path = args.output_dir
    overwrite: bool = bool(args.overwrite)

    try:
        pdf_files = _list_pdfs(input_dir)
    except (FileNotFoundError, NotADirectoryError) as exc:
        sys.stderr.write(f"{exc}\n")
        return 1

    if not pdf_files:
        sys.stderr.write(f"No PDF files found in {input_dir}\n")
        return 1

    for pdf_path in pdf_files:
        markdown_path = output_dir / f"{pdf_path.stem}.md"
        if markdown_path.exists() and not overwrite:
            sys.stderr.write(f"Skipping existing file (overwrite disabled): {markdown_path}\n")
            continue
        try:
            convert_pdf_to_markdown(pdf_path, markdown_path)
        except Exception as exc:  # pylint: disable=broad-except
            sys.stderr.write(f"Failed to convert {pdf_path}: {exc}\n")
            return 1
        else:
            sys.stdout.write(f"Converted: {pdf_path} -> {markdown_path}\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
