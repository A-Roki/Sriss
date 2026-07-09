"""
SwissSecAgent
FastAPI 应用入口
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config.settings import settings
from app.utils.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用启动/关闭时的生命周期管理"""
    # 启动时：初始化数据库
    init_db()
    print(f"  [OK] Database: {'SQLite (DEV)' if settings.IS_DEV else 'PostgreSQL (PROD)'}")
    print(f"  [OK] Vector Store: {'ChromaDB (DEV)' if settings.IS_DEV else 'Milvus (PROD)'}")
    print(f"  [OK] Cache: {'Memory (DEV)' if settings.IS_DEV else 'Redis (PROD)'}")
    print(f"  [OK] API Docs: http://localhost:8000/docs")
    yield
    # 关闭时：清理资源（如果需要）


app = FastAPI(
    title="SwissSecAgent",
    description="面向安全运营的多智能体协同威胁检测与自动响应平台",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["Health"])
async def root():
    return {"status": "ok", "service": "SwissSecAgent", "version": "0.1.0"}


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "service": "SwissSecAgent", "version": "0.1.0"}


@app.get("/status", tags=["Health"])
async def system_status():
    """查看当前运行模式和各组件状态"""
    from app.utils.vector_store import get_vector_store
    from app.utils.cache import get_cache

    store = get_vector_store()
    cache = get_cache()
    cache.set("status_test", "ok", ttl=60)

    return {
        "mode": settings.ENV,
        "database": "SQLite" if settings.IS_DEV else "PostgreSQL",
        "database_url": settings.DATABASE_URL.split(":///")[-1] if settings.IS_DEV else settings.DATABASE_URL,
        "vector_store": "ChromaDB" if settings.IS_DEV else "Milvus",
        "cache": "Memory" if settings.IS_DEV else "Redis",
        "cache_test": cache.get("status_test"),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
