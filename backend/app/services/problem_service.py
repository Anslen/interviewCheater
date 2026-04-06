# Copyright (c) 2026 Anslen
# Licensed under the MIT License. See LICENSE file in the project root for full license information.

"""Problem service for database operations."""

import logging
import uuid
from typing import Any, Dict, List, Optional

from app.models import Screenshot, Solution
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class ScreenshotService:
    """Service for screenshot operations."""

    @staticmethod
    def create_screenshot(
        db: Session,
        user_id: str,
        session_id: str,
        image_path: str,
        image_size: Optional[int] = None,
        image_base64: Optional[str] = None,
    ) -> Screenshot:
        """Create a new screenshot record."""
        screenshot = Screenshot(
            id=uuid.uuid4(),
            user_id=user_id,
            session_id=session_id,
            image_path=image_path,
            image_size=image_size,
            image_base64=image_base64,
        )
        db.add(screenshot)
        db.commit()
        db.refresh(screenshot)
        logger.info(f"Created screenshot {screenshot.id}")
        return screenshot

    @staticmethod
    def get_screenshot(db: Session, screenshot_id: str) -> Optional[Screenshot]:
        """Get screenshot by ID."""
        try:
            screenshot_uuid = (
                uuid.UUID(screenshot_id) if isinstance(screenshot_id, str) else screenshot_id
            )
            return db.query(Screenshot).filter(Screenshot.id == screenshot_uuid).first()
        except (ValueError, AttributeError) as e:
            logger.error(f"Invalid screenshot ID format: {screenshot_id} - {str(e)}")
            return None

    @staticmethod
    def get_screenshots_by_session(
        db: Session, session_id: str, skip: int = 0, limit: int = 100
    ) -> List[Screenshot]:
        """Get all screenshots in a session."""
        return (
            db.query(Screenshot)
            .filter(Screenshot.session_id == session_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def delete_screenshot(db: Session, screenshot_id: str) -> bool:
        """Delete a screenshot and its related data."""
        try:
            screenshot_uuid = (
                uuid.UUID(screenshot_id) if isinstance(screenshot_id, str) else screenshot_id
            )
            screenshot = db.query(Screenshot).filter(Screenshot.id == screenshot_uuid).first()
            if screenshot:
                db.delete(screenshot)
                db.commit()
                logger.info(f"Deleted screenshot {screenshot_id}")
                return True
            return False
        except (ValueError, AttributeError) as e:
            logger.error(f"Invalid screenshot ID format: {screenshot_id} - {str(e)}")
            return False


class SolutionService:
    """Service for solution operations."""

    @staticmethod
    def create_solution_for_screenshot(
        db: Session,
        screenshot_id: str,
        approach: Optional[str] = None,
        explanation: Optional[str] = None,
        code_solution: Optional[str] = None,
        code_language: str = "python",
        time_complexity: Optional[str] = None,
        space_complexity: Optional[str] = None,
        raw_response: Optional[Dict[str, Any]] = None,
    ) -> Solution:
        """Create a new solution record for a screenshot (no problem_id required)."""
        # Convert screenshot_id to UUID if it's a string
        screenshot_uuid = (
            uuid.UUID(screenshot_id) if isinstance(screenshot_id, str) else screenshot_id
        )
        solution = Solution(
            id=uuid.uuid4(),
            screenshot_id=screenshot_uuid,
            approach=approach,
            explanation=explanation,
            code_solution=code_solution,
            code_language=code_language,
            time_complexity=time_complexity,
            space_complexity=space_complexity,
            raw_response=raw_response,
        )
        db.add(solution)
        db.commit()
        db.refresh(solution)
        logger.info(f"Created solution {solution.id} for screenshot {screenshot_id}")
        return solution

    @staticmethod
    def get_solution(db: Session, solution_id: str) -> Optional[Solution]:
        """Get solution by ID."""
        try:
            solution_uuid = uuid.UUID(solution_id) if isinstance(solution_id, str) else solution_id
            return db.query(Solution).filter(Solution.id == solution_uuid).first()
        except (ValueError, AttributeError) as e:
            logger.error(f"Invalid solution ID format: {solution_id} - {str(e)}")
            return None

    @staticmethod
    def get_solutions_by_screenshot(db: Session, screenshot_id: str) -> List[Solution]:
        """Get all solutions for a screenshot."""
        try:
            screenshot_uuid = (
                uuid.UUID(screenshot_id) if isinstance(screenshot_id, str) else screenshot_id
            )
            return db.query(Solution).filter(Solution.screenshot_id == screenshot_uuid).all()
        except (ValueError, AttributeError) as e:
            logger.error(f"Invalid screenshot ID format: {screenshot_id} - {str(e)}")
            return []

    @staticmethod
    def get_latest_solution_by_screenshot(db: Session, screenshot_id: str) -> Optional[Solution]:
        """Get the most recent solution for a screenshot."""
        try:
            screenshot_uuid = (
                uuid.UUID(screenshot_id) if isinstance(screenshot_id, str) else screenshot_id
            )
            return (
                db.query(Solution)
                .filter(Solution.screenshot_id == screenshot_uuid)
                .order_by(Solution.created_at.desc())
                .first()
            )
        except (ValueError, AttributeError) as e:
            logger.error(f"Invalid screenshot ID format: {screenshot_id} - {str(e)}")
            return None
