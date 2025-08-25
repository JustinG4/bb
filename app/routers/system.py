"""System and utility endpoints."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/health", tags=["system"])
async def health_check() -> dict:
    """Return basic health information."""
    return {"status": "ok", "services": ["langsmith", "sports_betting_agent"]}


@router.get("/api/v1/", tags=["system"])
async def api_info() -> dict:
    """Return high level API information."""
    return {
        "version": "1.0",
        "endpoints": [
            "/sports-betting/analyze/",
            "/sports-betting/history/",
            "/health",
            "/api/v1/",
        ],
        "features": ["sports analysis", "analysis history"],
    }
