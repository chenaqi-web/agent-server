from __future__ import annotations

import re
from pathlib import Path

from docx import Document as WordDocument


# 正则对象
QUESTION_RE = re.compile(r"^.+[？?]$")


def _normalize_lines(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


def _is_question_line(line: str) -> bool:
    return bool(QUESTION_RE.match(line))

# 切割QA
def split_qa_text(text: str) -> list[str]:
    """按问答结构拆分：遇到新问题行时，把之前累积内容收成一块。"""
    lines = _normalize_lines(text)
    chunks: list[list[str]] = []
    current: list[str] = []

    for line in lines:
        if _is_question_line(line):
            if current:
                chunks.append(current)
            current = [line]
            continue
        if current:
            current.append(line)

    if current:
        chunks.append(current)

    return ["\n".join(chunk) for chunk in chunks]


def read_docx_text(file_path: str | Path) -> str:
    path = Path(file_path)
    if path.suffix.lower() != ".docx":
        raise ValueError(f"只支持 .docx 文件: {path}")

    # 打开一个文档对象
    document = WordDocument(path)
    paragraphs: list[str] = []

    # 提取非空段落内容
    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        if text:
            paragraphs.append(text)

    # 最后拼接段落
    return "\n".join(paragraphs)


def run(file_path: str | Path) -> list[dict[str, str | int]]:
    """按问题切割，返回统一 chunk 列表。"""
    text = read_docx_text(file_path)
    contents: list[dict[str, str | int]] = []

    for chunk_no, chunk in enumerate(split_qa_text(text), start=1):
        title = chunk.split("\n", 1)[0]
        contents.append(
            {
                "chunk_no": chunk_no,
                "title": title,
                "content": chunk,
            }
        )
    return contents
