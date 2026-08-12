from typing import Any, Dict, List, Optional


from app.infras.vector.chroma_client import ChromaClient


class VectorDAO:
    """Chroma 向量数据库 DAO"""

    # 构造函数，拿到对应的client对象
    def __init__(self):
        self._client = ChromaClient()

    # 拿到对应的collection（集合）
    def _get_collection(self, collection_name: str):
        client = self._client.get_client()
        return client.get_or_create_collection(name=collection_name)

    async def create_collection(self, collection_name: str) -> Dict[str, Any]:
        client = self._client.get_client()
        collection = client.get_or_create_collection(name=collection_name)
        return {"name": collection.name, "count": collection.count()}

    async def delete_collection(self, collection_name: str) -> Dict[str, Any]:
        client = self._client.get_client()
        client.delete_collection(name=collection_name)
        return {"name": collection_name}

    # 拿到collection列表
    async def list_collections(self) -> List[Dict[str, Any]]:
        """列出所有集合及其统计信息。"""
        client = self._client.get_client()
        collections = client.list_collections()
        results: List[Dict[str, Any]] = []
        for coll in collections:
            results.append(
                {
                    "name": coll.name,
                    "count": coll.count(),
                }
            )
        return results

    async def list_documents(
        self, collection_name: str, offset: int, limit: int
    ) -> Dict[str, Any]:
        collection = self._client.get_client().get_collection(name=collection_name)
        results = collection.get(
            offset=offset,
            limit=limit,
            include=["metadatas", "documents"],
        )
        return {"total": collection.count(), "result": results}

    async def upsert(
        self,
        collection_name: str,
        ids: List[str],
        documents: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """写入或更新向量文档(支持批量)"""
        try:
            collection = self._get_collection(collection_name)
            collection.upsert(
                ids=ids,
                documents=documents,
                metadatas=metadatas,
            )

            return {"upserted_count": len(ids), "ids": ids}
        except Exception as e:
            raise Exception(f"Chroma upsert 失败: {e}") from e

    async def search(
        self,
        collection_name: str,
        query_text: str,
        top_k: int = 10,
        where: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """语义搜索向量文档"""
        try:
            collection = self._get_collection(collection_name)
            results = collection.query(
                query_texts=[query_text],
                n_results=top_k,
                where=where,
                include=["metadatas", "documents", "distances"],
            )

            formatted_results: List[Dict[str, Any]] = []
            ids = results.get("ids", [[]])[0]
            documents = results.get("documents", [[]])[0]
            metadatas = results.get("metadatas", [[]])[0]
            distances = results.get("distances", [[]])[0]

            for idx, doc_id in enumerate(ids):
                metadata = metadatas[idx] if idx < len(metadatas) else {}
                distance = distances[idx] if idx < len(distances) else None
                score = 1 / (1 + distance) if distance is not None else None

                item = {
                    "id": doc_id,
                    "score": score,
                    "distance": distance,
                    "content": documents[idx] if idx < len(documents) else "",
                }
                if metadata:
                    item.update(metadata)
                formatted_results.append(item)


            return {"result": formatted_results, "filter_matched_count": len(formatted_results)}
        except Exception as e:
            raise Exception(f"Chroma search 失败: {e}") from e

    async def delete(
        self,
        collection_name: str,
        ids: List[str],
    ) -> Dict[str, Any]:
        """按 ID 删除向量文档"""
        try:
            collection = self._get_collection(collection_name)
            collection.delete(ids=ids)

            return {"deleted_count": len(ids), "ids": ids}
        except Exception as e:
            raise Exception(f"Chroma delete 失败: {e}") from e


