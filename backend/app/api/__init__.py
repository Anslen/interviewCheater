"""API routes."""

from app.api.audio import router as audio_router
from app.api.screenshot import router as screenshot_router

__all__ = ["screenshot_router", "audio_router"]
