from fastapi import APIRouter, Body, Depends, Path, Query, status

from app.core.responses import api_response
from app.domain.schemas import VectorDocumentData, VectorSearchQuery
from app.domain.services.vector_service import VectorService

router = APIRouter(prefix="/vector", tags=["向量检索"])


@router.post("/save/{collection_name}")
async def save_vector_document(
    collection_name: str = Path(..., description="集合名称"),
    document: VectorDocumentData = Body(..., description="向量文档数据"),
    vector_service: VectorService = Depends(),
):
    """向量文档 upsert（支持自定义集合名称）"""
    if not collection_name:
        return api_response(code=status.HTTP_400_BAD_REQUEST, msg="请输入集合名称")
    if not document.content:
        return api_response(code=status.HTTP_400_BAD_REQUEST, msg="请输入正文(content)")
    if not document.doc_id:
        return api_response(code=status.HTTP_400_BAD_REQUEST, msg="请输入源文档 ID(doc_id)")
    if document.chunk_no is None:
        return api_response(code=status.HTTP_400_BAD_REQUEST, msg="请输入分块序号(chunk_no)")
    if not document.knowledge_type:
        return api_response(code=status.HTTP_400_BAD_REQUEST, msg="请输入知识类型(knowledge_type)")

    result = await vector_service.upsert_document(collection_name, document)
    return api_response(code=status.HTTP_200_OK, msg="success", data=result)


@router.post("/search/{collection_name}")
async def search_vector_documents(
    collection_name: str = Path(..., description="集合名称"),
    query: VectorSearchQuery = Body(..., description="检索参数"),
    vector_service: VectorService = Depends(),
):
    """向量语义检索（支持 metadata 过滤）"""
    if not collection_name:
        return api_response(code=status.HTTP_400_BAD_REQUEST, msg="请输入集合名称")
    if not query.content:
        return api_response(code=status.HTTP_400_BAD_REQUEST, msg="请输入检索文本(content)")

    results = await vector_service.search_documents(collection_name, query)
    return api_response(code=status.HTTP_200_OK, msg="success", data=results)


@router.delete("/delete/{collection_name}")
async def delete_vector_documents(
    collection_name: str = Path(..., description="集合名称"),
    chunk_ids: list[str] = Body(..., description="要删除的 chunk_id 列表"),
    vector_service: VectorService = Depends(),
):
    """按 chunk_id 删除向量文档"""
    if not collection_name:
        return api_response(code=status.HTTP_400_BAD_REQUEST, msg="请输入集合名称")
    if not chunk_ids:
        return api_response(code=status.HTTP_400_BAD_REQUEST, msg="请输入要删除的 chunk_id 列表")

    result = await vector_service.delete_documents(collection_name, chunk_ids)
    return api_response(code=status.HTTP_200_OK, msg="success", data=result)


@router.get("/collections")
async def list_vector_collections(
    vector_service: VectorService = Depends(),
):
    """列出所有向量集合（含 chunk 数量等统计信息）"""
    collections = await vector_service.list_collections()
    return api_response(code=status.HTTP_200_OK, msg="success", data=collections)


@router.post("/collections/{collection_name}")
async def create_vector_collection(
    collection_name: str = Path(..., description="集合名称"),
    vector_service: VectorService = Depends(),
):
    """新增知识库集合。"""
    result = await vector_service.create_collection(collection_name.strip())
    return api_response(code=status.HTTP_200_OK, msg="success", data=result)


@router.delete("/collections/{collection_name}")
async def delete_vector_collection(
    collection_name: str = Path(..., description="集合名称"),
    vector_service: VectorService = Depends(),
):
    """删除知识库集合及其中的全部向量文档。"""
    result = await vector_service.delete_collection(collection_name)
    return api_response(code=status.HTTP_200_OK, msg="success", data=result)


@router.get("/collections/{collection_name}/documents")
async def list_vector_documents(
    collection_name: str = Path(..., description="集合名称"),
    page: int = Query(1, ge=1),
    page_size: int = Query(5, ge=1, le=5),
    vector_service: VectorService = Depends(),
):
    """分页展示指定知识库中的文档基础数据。"""
    result = await vector_service.list_documents(collection_name, page, page_size)
    return api_response(code=status.HTTP_200_OK, msg="success", data=result)
