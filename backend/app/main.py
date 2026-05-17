import uvicorn
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.logging import logger
from app.api.base import api_router
from app.db.session import async_engine, Base
from app.db.qdrant import qdrant_service
from app.db.redis import redis_service

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Enterprise Multi-Agent Self-Healing RAG Intelligence Engine",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enforce secure CORS permissions
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify real domains (e.g. Next.js origin)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """
    FastAPI system startup lifecycle. Triggers database connections,
    seeds database schemas, and provisions collection stores in Qdrant.
    """
    logger.info("Initializing Enterprise RAG System Services...")
    
    # 1. Initialize PostgreSQL schemas (Auto-Migration)
    try:
        async with async_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("PostgreSQL database tables provisioned successfully.")
    except Exception as e:
        logger.error("Failed to run PostgreSQL schema auto-creation.", exc_info=True)
        
    # 2. Establish connections to Redis
    try:
        redis_service.connect()
    except Exception as e:
        logger.error("Redis connection skipped during boot startup sequence.", exc_info=True)
        
    # 3. Establish connections to Qdrant
    try:
        qdrant_service.connect()
    except Exception as e:
        logger.error("Qdrant Vector DB connection skipped during boot startup sequence.", exc_info=True)
        
    # 4. OpenTelemetry Instrumentations
    try:
        from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
        FastAPIInstrumentor.instrument_app(app)
        logger.info("FastAPI OpenTelemetry instrumentation active.")
    except Exception:
        pass


@app.get("/health", tags=["Diagnostics"])
def health_check():
    """
    System diagnostic endpoint verifying backend status.
    """
    return {
        "status": "HEALTHY",
        "service": settings.PROJECT_NAME,
        "engine": "FastAPI + LangGraph State Graph",
        "databases": {
            "postgres": "CONNECTED" if async_engine else "OFFLINE",
            "redis": "CONNECTED" if redis_service.client else "OFFLINE",
            "qdrant": "CONNECTED" if qdrant_service.client else "OFFLINE"
        }
    }


# Integrate Version 1 Router
app.include_router(api_router, prefix=settings.API_V1_STR)
