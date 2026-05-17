from fastapi import APIRouter
from app.api import auth, query, ingestion, metrics, agents

api_router = APIRouter()

# Register V1 Endpoints
api_router.include_router(auth.router)
api_router.include_router(ingestion.router)
api_router.include_router(query.router)
api_router.include_router(metrics.router)
api_router.include_router(agents.router)
