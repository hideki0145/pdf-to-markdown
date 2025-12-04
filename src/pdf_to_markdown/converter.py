"""PDF to Markdown converter using Docling."""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from typing import Any, Iterable

from docling.document_converter import DocumentConverter


def convert_pdf_to_markdown(input_path: Path, output_path: Path) -> None:
    """Convert a PDF file to Markdown and write it to the given output path.

    Docling で PDF 全体を一括変換し、ヘッダー/フッターと思しき行
    （ページ番号などの繰り返し行）を簡易的に除去します。画像は無視します。

    Args:
        input_path: Path to the PDF file to convert.
        output_path: Path to the Markdown file to create.

    Raises:
        FileNotFoundError: If the input file does not exist.
        ValueError: If Docling returns empty content.
    """
    pdf_path = Path(input_path)
    md_path = Path(output_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    md_path.parent.mkdir(parents=True, exist_ok=True)

    markdown_text = _convert_with_docling(pdf_path).strip()
    if not markdown_text:
        raise ValueError(f"No content extracted from PDF: {pdf_path}")

    cleaned_text = _strip_headers_and_footers(markdown_text)
    promoted_text = _promote_headings(cleaned_text)
    md_path.write_text(promoted_text, encoding="utf-8")


def _convert_with_docling(pdf_path: Path) -> str:
    converter = DocumentConverter()
    result = converter.convert(str(pdf_path))
    return _extract_markdown_text(result)


def _extract_markdown_text(result: Any) -> str:
    """Extract markdown text from Docling result in a tolerant way."""
    doc = getattr(result, "document", None)
    if doc is not None:
        for attr in ("export_to_markdown", "to_markdown", "as_markdown"):
            method = getattr(doc, attr, None)
            if callable(method):
                value = method()
                if isinstance(value, str):
                    return value

    for attr in ("text_content", "markdown", "content"):
        value = getattr(result, attr, None)
        if isinstance(value, str):
            return value

    if isinstance(result, str):
        return result

    return ""


def _strip_headers_and_footers(markdown_text: str) -> str:
    """Remove typical header/footer noise such as repeated page numbers."""
    lines = markdown_text.splitlines()
    normalized_counts = Counter(line.strip() for line in lines if line.strip())
    cleaned: list[str] = []

    for line in lines:
        normalized = line.strip()
        if _is_header_footer_line(normalized, normalized_counts):
            continue
        cleaned.append(line)

    return "\n".join(cleaned)


def _is_header_footer_line(normalized_line: str, counts: Counter[str]) -> bool:
    if not normalized_line:
        return False

    lower_line = normalized_line.lower()
    if re.fullmatch(r"(page\s+\d+|\d+)", lower_line):
        return True

    if counts[normalized_line] >= 3 and len(normalized_line) <= 64:
        return True

    return False


def _promote_headings(markdown_text: str) -> str:
    """Promote numbered section lines into Markdown headings."""
    lines = markdown_text.splitlines()
    result: list[str] = []

    for idx, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            result.append(line)
            continue
        if stripped.startswith("#"):
            result.append(line)
            continue

        prev_blank = idx == 0 or not lines[idx - 1].strip()
        next_blank = idx == len(lines) - 1 or not lines[idx + 1].strip()

        if _looks_like_heading(stripped, prev_blank, next_blank):
            level = _heading_level_from_numbering(stripped)
            heading = f"{'#' * level} {stripped}"
            result.append(heading)
        else:
            result.append(line)

    return "\n".join(result)


def _looks_like_heading(line: str, prev_blank: bool, next_blank: bool) -> bool:
    """Heuristic check for heading-like lines."""
    if not prev_blank and not next_blank:
        return False

    if len(line) > 80:
        return False

    if line.startswith(("-", "*", "•", "・", "‣")):
        return False

    if line[-1:] in {".", "。", "！", "!", "？", "?", "：", ":"}:
        return False

    if re.match(r"^\d+(\.\d+)*\s+\S", line):
        return True

    capital_ratio = _capital_ratio(line)
    if capital_ratio >= 0.6:
        return True

    return False


def _heading_level_from_numbering(line: str) -> int:
    match = re.match(r"^(?P<num>\d+(?:\.\d+)*)\s+\S", line)
    if match:
        depth = match.group("num").count(".") + 1
        return min(6, max(1, depth))
    return 2


def _capital_ratio(text: str) -> float:
    """Ratio of uppercase-like characters to all letters."""
    letters: Iterable[str] = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    uppercase = sum(1 for c in letters if c.isupper())
    return uppercase / len(letters)


# Usage example:
# convert_pdf_to_markdown(
#     Path("input_pdfs/example.pdf"),
#     Path("output_markdowns/example.md"),
# )
