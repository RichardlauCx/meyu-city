from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import engine, Base
from app.routers import events, terminals, modules


@asynccontextmanager
async def lifespan(app: FastAPI):
    """启动时创建表；生产环境建议改用 Alembic 迁移。"""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="MEYU CITY",
    version="0.1.0",
    description=(
        "Government-controllable AI urban response & public service delivery platform. "
        "Designed for Whole-of-Government (WoG) deployment in Malaysia."
    ),
    lifespan=lifespan,
)

app.include_router(events.router, prefix="/api/v1/events", tags=["events"])
app.include_router(terminals.router, prefix="/api/v1", tags=["terminals"])
app.include_router(modules.router, prefix="/api/v1/modules", tags=["modules"])


@app.get("/health")
def health():
    return {"status": "ok", "service": "MEYU CITY", "version": "0.1.0"}
