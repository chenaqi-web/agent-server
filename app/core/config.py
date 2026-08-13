from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # 服务启动的配置
    HOST: str = "127.0.0.1"
    PORT: int = 8080
    DEBUG: bool = True
    APP_NAME: str = "agent-server"
    API_V1_PREFIX: str = "/api/v1"

    # Chroma 向量数据库（默认连接本地 Chroma Server）
    CHROMA_MODE: str = "http"  # http | persistent
    CHROMA_HOST: str = "127.0.0.1"
    CHROMA_PORT: int = 8000
    CHROMA_TENANT: str = "default_tenant"
    CHROMA_DATABASE: str = "default_database"
    CHROMA_AUTH_TOKEN: str = "qwertyuiopasdfghjklzxcvbnm"
    CHROMA_PERSIST_PATH: str = "./data/chroma"  # persistent 模式时使用


settings = Settings()
