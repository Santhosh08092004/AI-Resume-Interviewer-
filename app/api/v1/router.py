from fastapi import APIRouter

from app.api.v1.endpoints import (
    assessments,
    candidates,
    health,
    ranking,
    resumes,
)

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(resumes.router)
api_router.include_router(candidates.router)
api_router.include_router(assessments.router)
api_router.include_router(ranking.router)
