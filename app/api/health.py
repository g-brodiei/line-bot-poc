"""Health check endpoint."""

from datetime import datetime, timezone

from fastapi import APIRouter

from app import __version__
from app.config import settings
from app.schemas.responses import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    Health check endpoint.

    Returns basic application status for monitoring and load balancers.
    """
    return HealthResponse(
        status="healthy",
        version=__version__,
        environment=settings.environment,
        timestamp=datetime.now(timezone.utc),
        line_configured=settings.line_configured,
        database_enabled=settings.database_enabled,
    )
