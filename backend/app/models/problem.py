# Copyright (c) 2026 Anslen
# Licensed under the MIT License. See LICENSE file in the project root for full license information.

"""Database models for screenshot and solution analysis."""

import uuid
from datetime import datetime

from app.core.database import Base
from sqlalchemy import JSON, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship


class Screenshot(Base):
    """Screenshot record."""

    __tablename__ = "screenshots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(String, nullable=False)  # Will be UUID in production
    session_id = Column(String, nullable=False)  # Will be UUID in production
    image_path = Column(String, nullable=False)
    image_size = Column(Integer)  # bytes
    image_base64 = Column(Text, nullable=True)  # For testing
    captured_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    solutions = relationship("Solution", back_populates="screenshot", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Screenshot {self.id} - {self.image_path}>"


class Solution(Base):
    """AI-generated solution for a screenshot."""

    __tablename__ = "solutions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    screenshot_id = Column(UUID(as_uuid=True), ForeignKey("screenshots.id"), nullable=False)
    approach = Column(Text)
    explanation = Column(Text)
    code_solution = Column(Text)
    code_language = Column(String, default="python")
    time_complexity = Column(String)
    space_complexity = Column(String)
    raw_response = Column(JSON, nullable=True)  # Store raw LLM response for debugging
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    screenshot = relationship("Screenshot", back_populates="solutions")

    def __repr__(self):
        return f"<Solution {self.id} for Screenshot {self.screenshot_id}>"
