# Copyright (c) 2026 Anslen
# Licensed under the MIT License. See LICENSE file in the project root for full license information.

"""API routes for screenshot and problem solving."""

import base64
import logging


from app.core.config import settings
from app.core.database import get_db
from app.schemas import (
    AnalyzeScreenshotResponse,
    ScreenshotResponse,
    SolutionResponse,
)
from app.services import (
    LLMService,
    ScreenshotService,
    SolutionService,
)
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/screenshot", tags=["Screenshot & Problem Solving"])


# ==================== Screenshot Routes ====================


@router.post("/capture", response_model=ScreenshotResponse)
async def capture_screenshot(
    file: UploadFile = File(...),
    user_id: str = Form(...),
    session_id: str = Form(...),
    db: Session = Depends(get_db),
):
    """
    Capture and save a screenshot.

    Args:
        file: Screenshot image file (PNG, JPG, etc.)
        user_id: User identifier
        session_id: Interview session identifier

    Returns:
        ScreenshotResponse with screenshot details
    """
    try:
        # Read and validate image
        contents = await file.read()

        # Validate image format by checking magic bytes
        valid_formats = {
            b"\xff\xd8\xff": "jpeg",  # JPEG
            b"\x89\x50\x4e\x47": "png",  # PNG
            b"\x47\x49\x46": "gif",  # GIF
            b"\x42\x4d": "bmp",  # BMP
        }
        is_valid_image = False
        for magic_bytes in valid_formats:
            if contents.startswith(magic_bytes):
                is_valid_image = True
                break

        if not is_valid_image:
            logger.error("Invalid image format: File does not match known image formats")
            raise HTTPException(
                status_code=400,
                detail="Invalid image format. Supported formats: JPEG, PNG, GIF, BMP",
            )

        # Check file size
        if len(contents) > settings.MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Max size: {settings.MAX_UPLOAD_SIZE / 1024 / 1024:.2f}MB",
            )

        # Save screenshot to database
        image_base64 = base64.b64encode(contents).decode("utf-8")
        image_path = f"{settings.uploads_path}/{file.filename}"

        # Save file to disk
        with open(image_path, "wb") as f:
            f.write(contents)

        screenshot = ScreenshotService.create_screenshot(
            db=db,
            user_id=user_id,
            session_id=session_id,
            image_path=image_path,
            image_size=len(contents),
            image_base64=image_base64,
        )

        return ScreenshotResponse(
            id=str(screenshot.id),
            user_id=screenshot.user_id,
            session_id=screenshot.session_id,
            image_path=screenshot.image_path,
            image_size=screenshot.image_size,
            captured_at=screenshot.captured_at,
            created_at=screenshot.created_at,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error capturing screenshot: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to capture screenshot: {str(e)}")


@router.get("/{screenshot_id}", response_model=ScreenshotResponse)
async def get_screenshot(screenshot_id: str, db: Session = Depends(get_db)):
    """Get screenshot details by ID."""
    screenshot = ScreenshotService.get_screenshot(db, screenshot_id)

    if not screenshot:
        raise HTTPException(status_code=404, detail=f"Screenshot {screenshot_id} not found")

    return ScreenshotResponse(
        id=str(screenshot.id),
        user_id=screenshot.user_id,
        session_id=screenshot.session_id,
        image_path=screenshot.image_path,
        image_size=screenshot.image_size,
        captured_at=screenshot.captured_at,
        created_at=screenshot.created_at,
    )


@router.delete("/{screenshot_id}")
async def delete_screenshot(screenshot_id: str, db: Session = Depends(get_db)):
    """Delete a screenshot and related data."""
    if not ScreenshotService.delete_screenshot(db, screenshot_id):
        raise HTTPException(status_code=404, detail=f"Screenshot {screenshot_id} not found")

    return {"status": "success", "message": f"Screenshot {screenshot_id} deleted"}


# ==================== Problem Analysis Routes ====================


@router.post("/analyze", response_model=AnalyzeScreenshotResponse)
async def analyze_screenshot_and_solve(
    screenshot_id: str = Query(...), db: Session = Depends(get_db)
):
    """
    Analyze screenshot using LLM to get solution.

    This endpoint:
    1. Retrieves the screenshot image
    2. Sends it to the LLM (OpenAI-compatible API)
    3. Saves the solution to database
    4. Returns the solution

    Args:
        screenshot_id: ID of the screenshot to analyze

    Returns:
        AnalyzeScreenshotResponse with solution only
    """
    try:
        # Get screenshot
        screenshot = ScreenshotService.get_screenshot(db, screenshot_id)
        if not screenshot:
            raise HTTPException(status_code=404, detail=f"Screenshot {screenshot_id} not found")

        # Check if solution already exists
        existing_solution = SolutionService.get_latest_solution_by_screenshot(db, screenshot_id)
        if existing_solution:
            return AnalyzeScreenshotResponse(
                status="success",
                screenshot_id=str(screenshot.id),
                solution=SolutionResponse(
                    id=str(existing_solution.id),
                    screenshot_id=str(existing_solution.screenshot_id),
                    approach=existing_solution.approach,
                    explanation=existing_solution.explanation,
                    code_solution=existing_solution.code_solution,
                    code_language=existing_solution.code_language,
                    time_complexity=existing_solution.time_complexity,
                    space_complexity=existing_solution.space_complexity,
                    created_at=existing_solution.created_at,
                ),
            )

        # Get image path
        logger.info(f"Analyzing screenshot {screenshot_id} with LLM")
        image_path = screenshot.image_path
        if not image_path:
            raise HTTPException(
                status_code=400, detail=f"Screenshot {screenshot_id} has no valid image path"
            )

        # Initialize LLM service (Volces Ark Responses API from .env)
        llm_service = LLMService()
        analysis_result = await llm_service.analyze_and_solve_from_image(image_path)

        data = analysis_result["data"]

        # Create solution record directly (no problem record)
        solution = SolutionService.create_solution_for_screenshot(
            db=db,
            screenshot_id=screenshot_id,
            approach=data.get("approach"),
            explanation=data.get("explanation"),
            code_solution=data.get("code_solution"),
            code_language="python",
            time_complexity=data.get("time_complexity"),
            space_complexity=data.get("space_complexity"),
            raw_response=data.get("raw_response"),
        )

        return AnalyzeScreenshotResponse(
            status="success",
            screenshot_id=str(screenshot.id),
            solution=SolutionResponse(
                id=str(solution.id),
                screenshot_id=str(solution.screenshot_id),
                approach=solution.approach,
                explanation=solution.explanation,
                code_solution=solution.code_solution,
                code_language=solution.code_language,
                time_complexity=solution.time_complexity,
                space_complexity=solution.space_complexity,
                created_at=solution.created_at,
            ),
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing screenshot: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to analyze screenshot: {str(e)}")
