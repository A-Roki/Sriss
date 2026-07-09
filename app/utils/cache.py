"""
缓存模块 - 自动切换开发/生产模式
DEV: 纯 Python dict（进程内内存缓存）
PROD: Redis
"""
import time
import logging
from threading import Lock
from config.settings import settings

logger = logging.getLogger(__name__)

_cache_instance = None


def get_cache():
    """获取缓存实例（单例）"""
    global _cache_instance
    if _cache_instance is not None:
        return _cache_instance

    if settings.IS_DEV:
        logger.info("使用内存缓存（DEV模式）")
        _cache_instance = MemoryCache()
    else:
        logger.info(f"使用 Redis（PROD模式）→ {settings.REDIS_HOST}:{settings.REDIS_PORT}")
        _cache_instance = RedisCache()
    return _cache_instance


class MemoryCache:
    """进程内内存缓存（DEV 模式），带过期时间"""

    def __init__(self):
        self._store = {}
        self._expires = {}
        self._lock = Lock()

    def get(self, key: str):
        with self._lock:
            if key in self._expires and time.time() > self._expires[key]:
                del self._store[key]
                del self._expires[key]
                return None
            return self._store.get(key)

    def set(self, key: str, value, ttl: int = 3600):
        """ttl: 过期时间（秒），默认1小时"""
        with self._lock:
            self._store[key] = value
            self._expires[key] = time.time() + ttl

    def delete(self, key: str):
        with self._lock:
            self._store.pop(key, None)
            self._expires.pop(key, None)

    def exists(self, key: str) -> bool:
        return self.get(key) is not None


class RedisCache:
    """Redis 缓存（PROD 模式）"""

    def __init__(self):
        import redis
        self.client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            password=settings.REDIS_PASSWORD,
            decode_responses=True,
        )

    def get(self, key: str):
        import json
        raw = self.client.get(key)
        if raw is None:
            return None
        try:
            return json.loads(raw)
        except (json.JSONDecodeError, TypeError):
            return raw

    def set(self, key: str, value, ttl: int = 3600):
        import json
        self.client.setex(key, ttl, json.dumps(value, default=str))

    def delete(self, key: str):
        self.client.delete(key)

    def exists(self, key: str) -> bool:
        return self.client.exists(key) > 0
