from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path
from typing import Any

# 把 agent-server 根目录加入 path，才能 import app.*
ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from app.domain.schemas import VectorDocumentData
from app.domain.services.vector_service import VectorService


DATA_DIR = ROOT_DIR / "data"
JSON_DIR = DATA_DIR / "json"

# ============== 在这里配置上传参数 ==========
# data/json/ 下的切割结果文件
JSON_NAME = "test切割结果.json"

# Chroma 集合名
COLLECTION_NAME = "test_knowledge"

# 原文档id
DOC_ID = "uuid"

# 知识库元数据
KNOWLEDGE_TYPE = "test"
KNOWLEDGE_DOMAIN = "test"
SOURCE = "test"
TAGS = None
# ==========================================


def chunk_to_document(chunk: dict[str, Any],*,doc_id: str) -> VectorDocumentData:
    chunk_no = chunk.get("chunk_no")
    content = (chunk.get("content") or "").strip()
    if chunk_no is None:
        raise ValueError(f"chunk 缺少 chunk_no: {chunk}")
    if not content:
        raise ValueError(f"chunk_no={chunk_no} 的 content 为空")

    return VectorDocumentData(
        doc_id=doc_id,
        chunk_no=int(chunk_no),
        content=content,
        title=chunk.get("title"),
        knowledge_type=KNOWLEDGE_TYPE,
        knowledge_domain=KNOWLEDGE_DOMAIN,
        tags=TAGS,
        source=SOURCE,
    )


async def upload_chunks(*,collection_name: str,doc_id: str,chunks: list[dict[str, Any]]) -> dict[str, Any]:
    service = VectorService()
    results: list[dict[str, Any]] = []

    for chunk in chunks:
        document = chunk_to_document(chunk, doc_id=doc_id)
        result = await service.upsert_document(collection_name, document)
        results.append(result)

    return {
        "collection_name": collection_name,
        "doc_id": doc_id,
        "uploaded_count": len(results),
        "chunk_ids": [f"{doc_id}_{chunk['chunk_no']}" for chunk in chunks],
    }


def main() -> None:
    # 拿到对应路径
    json_path = JSON_DIR / JSON_NAME
    if not json_path.exists():
        raise FileNotFoundError(f"未找到切割结果: {json_path}")

    # 提取json数据，根据对应内容拿到对应的结构
    chunks = json.loads(json_path.read_text(encoding="utf-8"))
    if not chunks:
        raise ValueError(f"切割结果为空: {json_path}")

    # 设置文件的唯一id
    doc_id = DOC_ID

    asyncio.run(
        upload_chunks(
            collection_name=COLLECTION_NAME,
            doc_id=doc_id,
            chunks=chunks,
        )
    )

    print("上传完成")


if __name__ == "__main__":
    main()
