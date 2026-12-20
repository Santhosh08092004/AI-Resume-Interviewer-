import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.errors import AppError
from app.db.session import create_all, init_engine

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_engine()
    create_all()
    yield


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="AI-driven resume assessment: parse, index, interview, evaluate, rank.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.api_v1_prefix)


@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message},
    )


@app.get("/health", response_model=dict)
def root_health() -> dict:
    return {"status": "ok", "app": settings.app_name, "version": "1.0.0"}


# Mount frontend static files
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def serve_index() -> FileResponse:
    return FileResponse("static/index.html")

