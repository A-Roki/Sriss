"""
数据库模块 - 自动切换开发/生产模式
DEV: SQLite（零依赖，本地文件）
PROD: PostgreSQL（需要 Docker）
"""
import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from config.settings import settings

logger = logging.getLogger(__name__)

# 创建引擎
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.IS_DEV,  # DEV 模式下打印 SQL，方便调试
    connect_args={"check_same_thread": False} if settings.IS_DEV else {},
)

# 会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ORM 基类
Base = declarative_base()


def init_db():
    """初始化数据库表（首次运行时创建）"""
    Base.metadata.create_all(bind=engine)
    mode = "DEV (SQLite)" if settings.IS_DEV else "PROD (PostgreSQL)"
    logger.info(f"数据库初始化完成 [{mode}] → {settings.DATABASE_URL.split(':///')[-1]}")


def get_db():
    """获取数据库会话（FastAPI 依赖注入用）"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# 启动时自动初始化
if __name__ == "__main__":
    init_db()
