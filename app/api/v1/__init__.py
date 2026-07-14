from fastapi import APIRouter

from app.api.v1.vector import router as vector_router
from app.core.config import settings

# 统一前缀名字
api_router = APIRouter(prefix=settings.API_V1_PREFIX)

# 加入路由
api_router.include_router(vector_router,tags=["vector"])
