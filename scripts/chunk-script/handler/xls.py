from __future__ import annotations

from pathlib import Path

from openpyxl import load_workbook


def _cell_text(value: object) -> str:
    if value is None:
        return ""
    return str(value).strip()


def run(file_path: str | Path) -> list[dict[str, str | int]]:
    """Excel 按行切割：第 1 列 title，第 2 列正文。"""
    path = Path(file_path)
    if path.suffix.lower() not in {".xlsx", ".xlsm"}:
        raise ValueError(f"只支持 .xlsx / .xlsm 文件: {path}")

    workbook = load_workbook(path, read_only=True, data_only=True)
    worksheet = workbook.active

    contents: list[dict[str, str | int]] = []
    chunk_no = 0

    for row in worksheet.iter_rows(values_only=True):
        if not row:
            continue

        title = _cell_text(row[0])
        body = _cell_text(row[1]) if len(row) > 1 else ""
        if not title and not body:
            continue

        chunk_no += 1
        content = title if not body else f"{title}\n{body}"
        contents.append(
            {
                "chunk_no": chunk_no,
                "title": title,
                "content": content,
            }
        )

    workbook.close()
    return contents
