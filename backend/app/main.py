from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.routes import analysis_types, health, reports
from app.core.config import settings
from app.db.database import initialize_database, seed_analysis_types


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize_database()
    seed_analysis_types()
    yield


app = FastAPI(title=settings.app_name, version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix=settings.api_prefix)
app.include_router(analysis_types.router, prefix=settings.api_prefix)
app.include_router(reports.router, prefix=settings.api_prefix)

settings.storage_root.mkdir(parents=True, exist_ok=True)
app.mount("/storage", StaticFiles(directory=settings.storage_root), name="storage")

# `npm run build` 이후에는 FastAPI 단일 프로세스에서도 완성된 UI를 제공할 수 있습니다.
if settings.frontend_dist.exists():
    app.mount("/", StaticFiles(directory=settings.frontend_dist, html=True), name="frontend")
