"""
FastAPI application entry point.

LINE Bot PoC - A clean, extensible LINE Bot base project.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.api import health_router, webhook_router
from app.config import settings

# Configure logging
logging.basicConfig(
    level=logging.DEBUG if settings.debug else logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler.

    Runs startup and shutdown logic.
    """
    # Startup
    logger.info(f"Starting LINE Bot PoC v{__version__}")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"LINE configured: {settings.line_configured}")
    logger.info(f"Database enabled: {settings.database_enabled}")

    if not settings.line_configured:
        logger.warning(
            "LINE credentials not configured. "
            "Set LINE_CHANNEL_ID, LINE_CHANNEL_SECRET, and LINE_CHANNEL_ACCESS_TOKEN."
        )

    yield

    # Shutdown
    logger.info("Shutting down LINE Bot PoC")


# Create FastAPI application
app = FastAPI(
    title="LINE Bot PoC",
    description="A clean, extensible LINE Bot base project",
    version=__version__,
    lifespan=lifespan,
    docs_url="/docs" if settings.is_development else None,
    redoc_url="/redoc" if settings.is_development else None,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.is_development else [],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health_router)
app.include_router(webhook_router)


@app.get("/", include_in_schema=False)
async def root():
    """Root endpoint - redirect to docs in development."""
    return {
        "name": "LINE Bot PoC",
        "version": __version__,
        "docs": "/docs" if settings.is_development else None,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8001,
        reload=settings.is_development,
    )
