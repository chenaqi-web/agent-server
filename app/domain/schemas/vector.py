from typing import List, Optional

from pydantic import BaseModel, Field


class VectorDocumentData(BaseModel):
    """
    向量文档数据模型（对齐 agentic TalkTrackVectorData 结构）
    """

    chunk_id: Optional[str] = Field(
        None, description="文档主键，建议 {doc_id}_{chunk_no}，幂等更新的关键"
    )
    doc_id: str = Field(..., description="源文档 ID")
    chunk_no: int = Field(..., description="分块序号")
    content: str = Field(..., description="正文，Chroma 会基于此字段做 embedding")
    title: Optional[str] = Field(None, description="文档标题/问题")
    knowledge_type: str = Field(..., description="知识类型，如 product_knowledge / faq")
    knowledge_domain: Optional[str] = Field(None, description="知识域/产品线细分")
    tags: Optional[List[str]] = Field(None, description="业务标签")
    source: Optional[str] = Field(None, description="来源")
    status: Optional[int] = Field(0, description="0 生效 / 1 下线")
    version: Optional[int] = Field(1, description="文档版本号")
    created_at: Optional[int] = Field(None, description="创建时间，秒级时间戳")
    updated_at: Optional[int] = Field(None, description="更新时间，秒级时间戳")
    ext: Optional[str] = Field(None, description="JSON 扩展字段")



class VectorSearchQuery(BaseModel):
    """
    向量检索查询模型
    """

    content: str = Field(..., description="检索查询文本")
    top_k: Optional[int] = Field(10, description="返回结果数量")
    knowledge_type: Optional[str] = Field(None, description="知识类型过滤")
    knowledge_domain: Optional[str] = Field(None, description="知识域过滤")
    tags: Optional[List[str]] = Field(None, description="业务标签过滤")
    source: Optional[str] = Field(None, description="来源过滤")
    doc_id: Optional[str] = Field(None, description="文档 ID 过滤")
    status: Optional[int] = Field(0, description="状态过滤，默认仅检索生效数据")
    version: Optional[int] = Field(None, description="版本号过滤")
    created_at_min: Optional[int] = Field(None, description="创建时间下限")
    created_at_max: Optional[int] = Field(None, description="创建时间上限")
    updated_at_min: Optional[int] = Field(None, description="更新时间下限")
    updated_at_max: Optional[int] = Field(None, description="更新时间上限")
