from __future__ import annotations

import re
from pathlib import Path

from docx import Document as WordDocument

MAJOR_SECTION_RE = re.compile(r"^[一二三四五六七八九十]+[.、．]")
SEPARATOR_RE = re.compile(r"^[-—_=\s]{6,}$")


def _normalize_lines(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


def _is_separator_line(line: str) -> bool:
    return bool(SEPARATOR_RE.match(line))


def _is_section_title(line: str) -> bool:
    return bool(MAJOR_SECTION_RE.match(line))


def read_docx_text(file_path: str | Path) -> str:
    path = Path(file_path)
    if path.suffix.lower() != ".docx":
        raise ValueError(f"只支持 .docx 文件: {path}")

    document = WordDocument(path)
    paragraphs: list[str] = []

    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        if text:
            paragraphs.append(text)

    return "\n".join(paragraphs)


def split_section_text(text: str) -> list[tuple[str, str]]:
    """按大标题切割，返回 (title, content) 列表。"""
    lines = [line for line in _normalize_lines(text) if not _is_separator_line(line)]
    chunks: list[tuple[str, list[str]]] = []
    current_title: str | None = None
    current_body: list[str] = []
    preamble: list[str] = []

    for line in lines:
        if _is_section_title(line):
            if current_title is not None:
                chunks.append((current_title, current_body))
            elif preamble:
                chunks.append((preamble[0], preamble[1:]))
                preamble = []

            current_title = line
            current_body = []
            continue

        if current_title is None:
            preamble.append(line)
            continue

        current_body.append(line)

    if current_title is not None:
        chunks.append((current_title, current_body))
    elif preamble:
        chunks.append((preamble[0], preamble[1:]))

    results: list[tuple[str, str]] = []
    for title, body_lines in chunks:
        body = "\n".join(body_lines).strip()
        content = title if not body else f"{title}\n{body}"
        results.append((title, content))
    return results


def run(file_path: str | Path) -> list[dict[str, str | int]]:
    """按大标题切割，返回统一 chunk 列表。"""
    text = read_docx_text(file_path)
    sections = split_section_text(text)

    contents: list[dict[str, str | int]] = []
    for chunk_no, (title, content) in enumerate(sections, start=1):
        contents.append(
            {
                "chunk_no": chunk_no,
                "title": title,
                "content": content,
            }
        )
    return contents
