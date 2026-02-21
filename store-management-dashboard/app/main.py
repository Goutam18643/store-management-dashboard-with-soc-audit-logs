"""Store Management Dashboard - Python, SQL, AWS, SOC."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from app.config import get_settings
from app.database import init_db
from app.routers import products, sales, soc

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    # shutdown if needed


app = FastAPI(
    title=settings.app_name,
    description="Store management with Python, SQL, AWS, and SOC tools",
    lifespan=lifespan,
)

app.include_router(products.router)
app.include_router(sales.router)
app.include_router(soc.router)

# Serve frontend
static_dir = Path(__file__).parent.parent / "frontend"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

    @app.get("/")
    async def index():
        return FileResponse(static_dir / "index.html")


@app.get("/api/health")
def health():
    return {"status": "ok", "app": settings.app_name}
