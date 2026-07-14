from __future__ import annotations

import json
from pathlib import Path

import handler.question as question
import handler.xls as xls
import handler.title as title


# agent-server/data
DATA_DIR = Path(__file__).resolve().parents[2] / "data"
DOCS_DIR = DATA_DIR / "docs"   # 源文件
JSON_DIR = DATA_DIR / "json"   # 切割结果

# ============== 在这里切换切割类型和文件路径 ============
# 可选: "question" | "title" | "xls"
CHUNK_TYPE = "question"

# 源文件名（放在 data/docs/ 下）
INPUT_NAME = "test.docx"

INPUT_PATH = DOCS_DIR / INPUT_NAME
OUTPUT_PATH = JSON_DIR / f"{Path(INPUT_NAME).stem}切割结果.json"
ENSURE_ASCII = False
# ==================================================

HANDLERS = {
    "question": question.run,
    "title": title.run,
    "xls": xls.run,
}


def main() -> None:
    handler = HANDLERS.get(CHUNK_TYPE)
    if handler is None:
        raise ValueError(f"不支持的 CHUNK_TYPE={CHUNK_TYPE!r}，可选: {list(HANDLERS)}")

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    JSON_DIR.mkdir(parents=True, exist_ok=True)

    if not INPUT_PATH.exists():
        raise FileNotFoundError(f"未找到源文件: {INPUT_PATH}")

    contents = handler(INPUT_PATH)
    OUTPUT_PATH.write_text(
        json.dumps(contents, ensure_ascii=ENSURE_ASCII, indent=2),
        encoding="utf-8",
    )
    print(f"[{CHUNK_TYPE}] 切割完成，共 {len(contents)} 条")
    print(f"输出: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
