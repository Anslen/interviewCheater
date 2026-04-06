# Copyright (c) 2026 Anslen
# Licensed under the MIT License. See LICENSE file in the project root for full license information.

"""FastAPI application factory."""

from app.api import audio_router, screenshot_router
from app.core.config import settings
from app.core.database import init_db
from app.core.logging import logger
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Initialize database
init_db()


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""

    app = FastAPI(
        title=settings.PROJECT_NAME,
        description=settings.PROJECT_DESCRIPTION,
        version="1.0.0",
        debug=settings.DEBUG,
    )

    # Configure CORS
    cors_origins = settings.ALLOWED_ORIGINS
    if settings.ENVIRONMENT == "development":
        # Allow localhost variants in development
        cors_origins = sorted(list(set(cors_origins + ["http://localhost", "http://127.0.0.1", "http://localhost:8000"])))

    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization"],
    )

    # Mount static files
    app.mount("/static", StaticFiles(directory="app/static"), name="static")

    # Include routers
    app.include_router(screenshot_router, prefix=settings.API_V1_STR)
    app.include_router(audio_router, prefix=settings.API_V1_STR)

    # Health check endpoint
    @app.get("/health")
    async def health_check():
        """Health check endpoint."""
        return {
            "status": "healthy",
            "service": settings.PROJECT_NAME,
            "environment": settings.ENVIRONMENT,
        }

    # Root endpoint
    @app.get("/")
    async def root():
        """Root endpoint."""
        return {
            "message": "Welcome to InterviewCheater API",
            "version": "1.0.0",
            "docs_url": "/docs",
            "openapi_url": "/openapi.json",
        }

    logger.info(f"Application created: {settings.PROJECT_NAME}")

    return app


app = create_app()
