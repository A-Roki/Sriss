"""
应用配置管理
开发模式(DEV): SQLite + ChromaDB + 内存缓存 (不需要 Docker)
生产模式(PROD): PostgreSQL + Milvus + Redis (需要 Docker)
"""
import os
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)


class Settings:
    PROJECT_NAME: str = "SwissSecAgent"
    VERSION: str = "0.1.0"

    # ============================================
    # 运行模式: DEV = 零依赖 / PROD = Docker
    # ============================================
    ENV: str = os.getenv("ENV", "DEV")

    @property
    def IS_DEV(self) -> bool:
        return self.ENV.upper() == "DEV"

    @property
    def IS_PROD(self) -> bool:
        return self.ENV.upper() == "PROD"

    # ============================================
    # 深信服 AI 平台
    # ============================================
    SANGFOR_API_KEY: str = os.getenv("SANGFOR_API_KEY", "")
    SANGFOR_OPS_GPT_ENDPOINT: str = os.getenv("SANGFOR_OPS_GPT_ENDPOINT", "")
    SANGFOR_DETECT_GPT_ENDPOINT: str = os.getenv("SANGFOR_DETECT_GPT_ENDPOINT", "")

    # ============================================
    # 数据库 (DEV=SQLite, PROD=PostgreSQL)
    # ============================================
    POSTGRES_HOST: str = os.getenv("POSTGRES_HOST", "localhost")
    POSTGRES_PORT: int = int(os.getenv("POSTGRES_PORT", "5432"))
    POSTGRES_USER: str = os.getenv("POSTGRES_USER", "secagent")
    POSTGRES_PASSWORD: str = os.getenv("POSTGRES_PASSWORD", "secagent123")
    POSTGRES_DB: str = os.getenv("POSTGRES_DB", "swiss_sec_agent")

    @property
    def DATABASE_URL(self) -> str:
        if self.IS_DEV:
            db_path = Path(__file__).parent.parent / "data" / "swiss_sec_agent.db"
            db_path.parent.mkdir(parents=True, exist_ok=True)
            return f"sqlite:///{db_path}"
        return (
            f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # ============================================
    # Redis (DEV=skip, PROD=Redis)
    # ============================================
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_PASSWORD: str = os.getenv("REDIS_PASSWORD", "") or None

    # ============================================
    # 向量数据库 (DEV=ChromaDB, PROD=Milvus)
    # ============================================
    MILVUS_HOST: str = os.getenv("MILVUS_HOST", "localhost")
    MILVUS_PORT: int = int(os.getenv("MILVUS_PORT", "19530"))
    CHROMA_PERSIST_DIR: str = str(Path(__file__).parent.parent / "data" / "chroma_db")

    # ============================================
    # JWT
    # ============================================
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "dev-secret")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    JWT_EXPIRE_MINUTES: int = int(os.getenv("JWT_EXPIRE_MINUTES", "1440"))

    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()
