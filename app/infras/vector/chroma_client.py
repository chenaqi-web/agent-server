import threading
from typing import Optional

import chromadb
from chromadb.api import ClientAPI
from loguru import logger

from app.core.config import settings


class ChromaClient:
    """Chroma 向量数据库客户端单例
    整个应用只需要维护一个 Chroma 连接，避免每次请求都重新建连接。
    用法：ChromaClient().get_client()
    """

    _instance: Optional["ChromaClient"] = None
    _lock = threading.Lock()

    def __new__(cls) -> "ChromaClient":
        """控制实例创建，实现单例模式。
        1. 第一次 if：实例已存在时直接返回，避免每次都抢锁，提高性能
        2. with self._lock：只有第一次创建时才加锁，保证线程安全
        3. 第二次 if：防止多个线程同时通过第一次检查后重复创建实例
        """
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    # 先占位，真正的 Chroma 连接在 get_client() 里延迟创建
                    cls._instance._client = None
        return cls._instance

    def get_client(self) -> ClientAPI:
        """获取 Chroma 原生客户端，延迟初始化（用到时才建连）。"""
        if self._client is None:
            with self._lock:
                if self._client is None:
                    self._client = self._create_client()
        return self._client

    def _create_client(self) -> ClientAPI:
        """根据配置创建具体类型的 Chroma 客户端。
        - http：连接本地/远程 Chroma Server
        - persistent：不启服务，直接把向量数据存到本地文件夹
        """
        mode = settings.CHROMA_MODE.lower()
        if mode == "persistent":
            logger.info("初始化 Chroma PersistentClient: {}", settings.CHROMA_PERSIST_PATH)
            return chromadb.PersistentClient(path=settings.CHROMA_PERSIST_PATH)

        logger.info(
            "连接本地 Chroma Server: {}:{}",
            settings.CHROMA_HOST,
            settings.CHROMA_PORT,
        )
        headers = None
        if settings.CHROMA_AUTH_TOKEN:
            headers = {"Authorization": f"Bearer {settings.CHROMA_AUTH_TOKEN}"}

        return chromadb.HttpClient(
            host=settings.CHROMA_HOST,
            port=settings.CHROMA_PORT,
            tenant=settings.CHROMA_TENANT,
            database=settings.CHROMA_DATABASE,
            headers=headers,
        )
