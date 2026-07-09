"""
SwissSecAgent
FastAPI Application Entry Point
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from config.settings import settings
from app.utils.database import init_db

templates = Jinja2Templates(directory="templates")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup/shutdown lifecycle"""
    init_db()
    print(f"  [OK] Database: {'SQLite (DEV)' if settings.IS_DEV else 'PostgreSQL (PROD)'}")
    print(f"  [OK] Vector Store: {'ChromaDB (DEV)' if settings.IS_DEV else 'Milvus (PROD)'}")
    print(f"  [OK] Cache: {'Memory (DEV)' if settings.IS_DEV else 'Redis (PROD)'}")
    print(f"  [OK] Dashboard: http://localhost:8000")
    print(f"  [OK] API Docs: http://localhost:8000/docs")
    yield


app = FastAPI(
    title="SwissSecAgent",
    description="Multi-Agent Collaborative Threat Detection & Auto-Response Platform",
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

# Static files (CSS, JS)
app.mount("/static", StaticFiles(directory="static"), name="static")


def _ctx(request: Request) -> dict:
    """Shared template context"""
    return {
        "request": request,
        "env_mode": settings.ENV,
        "version": settings.VERSION,
    }


# ===========================================================
# Page Routes (Frontend)
# ===========================================================

@app.get("/", tags=["Pages"])
async def dashboard(request: Request):
    """Main security operations dashboard"""
    return templates.TemplateResponse(request, "index.html", _ctx(request))


@app.get("/agents", tags=["Pages"])
async def agents_page(request: Request):
    """Agent cluster management page"""
    return templates.TemplateResponse(request, "pages/agents.html", _ctx(request))


@app.get("/alerts", tags=["Pages"])
async def alerts_page(request: Request):
    """Alert management page"""
    return templates.TemplateResponse(request, "pages/alerts.html", _ctx(request))


@app.get("/vulnerabilities", tags=["Pages"])
async def vulnerabilities_page(request: Request):
    """Vulnerability management page"""
    return templates.TemplateResponse(request, "pages/vulnerabilities.html", _ctx(request))


@app.get("/compliance", tags=["Pages"])
async def compliance_page(request: Request):
    """Compliance check page"""
    return templates.TemplateResponse(request, "pages/compliance.html", _ctx(request))


@app.get("/knowledge", tags=["Pages"])
async def knowledge_page(request: Request):
    """Knowledge base page"""
    return templates.TemplateResponse(request, "pages/knowledge.html", _ctx(request))


@app.get("/status-page", tags=["Pages"])
async def status_page(request: Request):
    """System status page"""
    return templates.TemplateResponse(request, "pages/status.html", _ctx(request))


# ===========================================================
# API Routes (Backend)
# ===========================================================

@app.get("/api/health", tags=["API"])
async def health_check():
    return {"status": "healthy", "service": "SwissSecAgent", "version": "0.1.0"}


@app.get("/api/status", tags=["API"])
async def system_status():
    """Runtime mode and component status"""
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
