# Copyright (c) 2026 Anslen
# Licensed under the MIT License. See LICENSE file in the project root for full license information.

"""Pydantic schemas for request/response validation."""

from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field

# ==================== Screenshot Schemas ====================


class ScreenshotBase(BaseModel):
    """Base screenshot schema."""

    user_id: str
    session_id: str


class ScreenshotCreate(ScreenshotBase):
    """Schema for creating screenshot."""

    image_base64: Optional[str] = None
    image_path: Optional[str] = None


class ScreenshotResponse(ScreenshotBase):
    """Schema for screenshot response."""

    id: str
    image_path: str
    image_size: Optional[int] = None
    captured_at: datetime
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== Solution Schemas ====================


class SolutionBase(BaseModel):
    """Base solution schema."""

    approach: Optional[str] = None
    explanation: Optional[str] = None
    code_solution: Optional[str] = None
    code_language: str = "python"
    time_complexity: Optional[str] = None
    space_complexity: Optional[str] = None


class SolutionCreate(SolutionBase):
    """Schema for creating solution."""

    screenshot_id: str


class SolutionResponse(SolutionBase):
    """Schema for solution response."""

    id: str
    screenshot_id: str
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== Analysis Response Schemas ====================


class AnalyzeScreenshotResponse(BaseModel):
    """Response for screenshot analysis - only returns the LLM solution."""

    status: str = "success"
    screenshot_id: str
    solution: SolutionResponse


# ==================== Error Response Schemas ====================


class ErrorResponse(BaseModel):
    """Error response schema."""

    status: str = "error"
    error_code: str
    message: str
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
