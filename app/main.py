"""Main FastAPI application for sports betting AI agent."""

import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from config import settings
from .routers import sports_betting, system


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    # Configure LangSmith environment
    if settings.langchain_api_key:
        os.environ["LANGCHAIN_API_KEY"] = settings.langchain_api_key
    if settings.langchain_project:
        os.environ["LANGCHAIN_PROJECT"] = settings.langchain_project
    if settings.langchain_endpoint:
        os.environ["LANGCHAIN_ENDPOINT"] = settings.langchain_endpoint
    os.environ["LANGCHAIN_TRACING_V2"] = str(settings.langchain_tracing_v2).lower()

    app = FastAPI(title="Sports Betting Analysis API", version="1.0.0")

    # Include routers
    app.include_router(system.router)
    app.include_router(sports_betting.router)

    # Serve frontend dashboard
    frontend_path = Path(__file__).resolve().parent.parent / "frontend" / "index.html"

    @app.get("/", response_class=HTMLResponse)
    async def index() -> HTMLResponse:
        """Return the dashboard interface."""
        return HTMLResponse(frontend_path.read_text(encoding="utf-8"))

    return app


app = create_app()
