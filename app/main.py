from fastapi import FastAPI

# 导入配置文件
from app.core.config import settings

# 加入路由
from app.api import setup_routers
app = FastAPI(title=settings.APP_NAME)
setup_routers(app)


# 程序入口
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
