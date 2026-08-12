import time
from typing import Any, Dict, List, Optional

from app.infras.vector.vector_dao import VectorDAO
from app.domain.schemas import VectorDocumentData, VectorSearchQuery


class VectorService:
    """向量存储与检索服务"""

    # 构造函数，拿到dao
    def __init__(self):
        self.dao = VectorDAO()

    def get_chunk_id(self, doc: VectorDocumentData) -> str:
        if doc.chunk_id:
            return doc.chunk_id
        return f"{doc.doc_id}_{doc.chunk_no}"

    def _serialize_tags(self, tags: Optional[List[str]]) -> Optional[str]:
        if not tags:
            return None
        return ",".join(tags)

    def _deserialize_tags(self, tags_value: Any) -> List[str]:
        if not tags_value:
            return []
        if isinstance(tags_value, list):
            return tags_value
        return [tag for tag in str(tags_value).split(",") if tag]

    def to_metadata(self, doc: VectorDocumentData) -> Dict[str, Any]:
        """将文档模型转换为 Chroma metadata（仅支持标量类型）"""
        now_ts = int(time.time())
        chunk_id = self.get_chunk_id(doc)

        metadata: Dict[str, Any] = {
            "chunk_id": chunk_id,
            "doc_id": doc.doc_id,
            "chunk_no": doc.chunk_no,
            "knowledge_type": doc.knowledge_type,
            "source": doc.source or "",
            "status": doc.status if doc.status is not None else 0,
            "version": doc.version if doc.version is not None else 1,
            "created_at": doc.created_at or now_ts,
            "updated_at": doc.updated_at or now_ts,
        }

        optional_fields = {
            "title": doc.title,
            "knowledge_domain": doc.knowledge_domain,
            "ext": doc.ext,
        }
        for key, value in optional_fields.items():
            if value is not None and value != "":
                metadata[key] = value

        tags = self._serialize_tags(doc.tags)
        if tags:
            metadata["tags"] = tags

        return metadata

    def _append_range_filter(
        self,
        conditions: List[Dict[str, Any]],
        field: str,
        min_value: Optional[int] = None,
        max_value: Optional[int] = None,
    ) -> None:
        if min_value is not None:
            conditions.append({field: {"$gte": min_value}})
        if max_value is not None:
            conditions.append({field: {"$lte": max_value}})

    def _build_where_filter(self, query: VectorSearchQuery) -> Optional[Dict[str, Any]]:
        conditions: List[Dict[str, Any]] = []

        if query.knowledge_type:
            conditions.append({"knowledge_type": {"$eq": query.knowledge_type}})
        if query.knowledge_domain:
            conditions.append({"knowledge_domain": {"$eq": query.knowledge_domain}})
        if query.source:
            conditions.append({"source": {"$eq": query.source}})
        if query.doc_id:
            conditions.append({"doc_id": {"$eq": query.doc_id}})
        if query.status is not None:
            conditions.append({"status": {"$eq": query.status}})
        if query.version is not None:
            conditions.append({"version": {"$eq": query.version}})

        self._append_range_filter(
            conditions, "created_at", query.created_at_min, query.created_at_max
        )
        self._append_range_filter(
            conditions, "updated_at", query.updated_at_min, query.updated_at_max
        )

        if not conditions:
            return None
        if len(conditions) == 1:
            return conditions[0]
        return {"$and": conditions}

    def _match_tags(self, item_tags: Any, required_tags: List[str]) -> bool:
        if not required_tags:
            return True
        existing = set(self._deserialize_tags(item_tags))
        return all(tag in existing for tag in required_tags)

    # 这里只是插入或者更新一个chunk
    async def upsert_document(self,collection_name: str,document: VectorDocumentData) -> Dict[str, Any]:
        chunk_id = self.get_chunk_id(document)
        metadata = self.to_metadata(document)
        embedding_text = document.content
        # 提高召回率
        if document.title:
             embedding_text = f"{document.title}\n{document.content}"

        return await self.dao.upsert(
            collection_name=collection_name,
            ids=[chunk_id],
            documents=[embedding_text],
            metadatas=[metadata],
        )

    async def search_documents(self,collection_name: str,query: VectorSearchQuery) -> List[Dict[str, Any]]:
        where = self._build_where_filter(query)
        top_k = query.top_k or 10
        fetch_k = top_k * 3 if query.tags else top_k

        results = await self.dao.search(
            collection_name=collection_name,
            query_text=query.content,
            top_k=fetch_k,
            where=where,
        )

        formatted_results: List[Dict[str, Any]] = []
        for item in results["result"]:
            if not self._match_tags(item.get("tags"), query.tags or []):
                continue

            formatted_results.append(
                {
                    "chunk_id": item.get("chunk_id") or item.get("id"),
                    "doc_id": item.get("doc_id", ""),
                    "chunk_no": item.get("chunk_no", 0),
                    "score": item.get("score"),
                    "distance": item.get("distance"),
                    "content": item.get("content", ""),
                    "title": item.get("title", ""),
                    "knowledge_type": item.get("knowledge_type", ""),
                    "knowledge_domain": item.get("knowledge_domain", ""),
                    "tags": self._deserialize_tags(item.get("tags")),
                    "source": item.get("source", ""),
                    "status": item.get("status", 0),
                    "version": item.get("version", 1),
                    "created_at": item.get("created_at"),
                    "updated_at": item.get("updated_at"),
                    "ext": item.get("ext", ""),
                }
            )
            if len(formatted_results) >= top_k:
                break

        return formatted_results

    async def delete_documents(self,collection_name: str,chunk_ids: List[str]) -> Dict[str, Any]:
        return await self.dao.delete(collection_name=collection_name, ids=chunk_ids)

    async def list_collections(self) -> List[Dict[str, Any]]:
        return await self.dao.list_collections()

    async def create_collection(self, collection_name: str) -> Dict[str, Any]:
        return await self.dao.create_collection(collection_name)

    async def delete_collection(self, collection_name: str) -> Dict[str, Any]:
        return await self.dao.delete_collection(collection_name)

    async def list_documents(
        self, collection_name: str, page: int, page_size: int
    ) -> Dict[str, Any]:
        offset = (page - 1) * page_size
        results = await self.dao.list_documents(collection_name, offset, page_size)
        raw = results["result"]
        ids = raw.get("ids", [])
        documents = raw.get("documents", []) or []
        metadatas = raw.get("metadatas", []) or []
        items: List[Dict[str, Any]] = []
        for index, chunk_id in enumerate(ids):
            metadata = metadatas[index] if index < len(metadatas) else {}
            items.append(
                {
                    "chunk_id": chunk_id,
                    "doc_id": metadata.get("doc_id", ""),
                    "chunk_no": metadata.get("chunk_no", 0),
                    "title": metadata.get("title", ""),
                    "source": metadata.get("source", ""),
                    "knowledge_type": metadata.get("knowledge_type", ""),
                    "status": metadata.get("status", 0),
                    "created_at": metadata.get("created_at"),
                    "updated_at": metadata.get("updated_at"),
                    "content": documents[index] if index < len(documents) else "",
                }
            )
        return {"total": results["total"], "page": page, "page_size": page_size, "items": items}
