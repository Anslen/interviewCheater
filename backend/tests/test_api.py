"""Integration tests for API endpoints."""

import io

import pytest
from app.services import ScreenshotService, SolutionService


class TestScreenshotAPI:
    """Tests for screenshot API endpoints."""

    def test_capture_screenshot_success(self, client, test_user_id, test_session_id, sample_image):
        """Test successful screenshot capture."""
        response = client.post(
            "/api/v1/screenshot/capture",
            data={"user_id": test_user_id, "session_id": test_session_id},
            files={"file": ("test.png", sample_image, "image/png")},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["user_id"] == test_user_id
        assert data["session_id"] == test_session_id
        assert "id" in data
        assert "captured_at" in data

    def test_capture_screenshot_invalid_image(self, client, test_user_id, test_session_id):
        """Test screenshot capture with invalid image."""
        response = client.post(
            "/api/v1/screenshot/capture",
            data={"user_id": test_user_id, "session_id": test_session_id},
            files={"file": ("test.txt", io.BytesIO(b"not an image"), "text/plain")},
        )

        assert response.status_code == 400
        assert "Invalid image format" in response.json()["detail"]

    def test_get_screenshot_success(self, client, db_session, test_user_id, test_session_id):
        """Test retrieving screenshot."""
        # Create screenshot
        screenshot = ScreenshotService.create_screenshot(
            db=db_session,
            user_id=test_user_id,
            session_id=test_session_id,
            image_path="/tmp/test.png",
        )

        response = client.get(f"/api/v1/screenshot/{screenshot.id}")

        assert response.status_code == 200
        data = response.json()
        assert str(data["id"]) == str(screenshot.id)
        assert data["user_id"] == test_user_id

    def test_get_screenshot_not_found(self, client):
        """Test getting nonexistent screenshot."""
        response = client.get("/api/v1/screenshot/nonexistent")

        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_delete_screenshot_success(self, client, db_session, test_user_id, test_session_id):
        """Test deleting screenshot."""
        # Create screenshot
        screenshot = ScreenshotService.create_screenshot(
            db=db_session,
            user_id=test_user_id,
            session_id=test_session_id,
            image_path="/tmp/test.png",
        )

        response = client.delete(f"/api/v1/screenshot/{screenshot.id}")

        assert response.status_code == 200
        assert "success" in response.json()["status"]

        # Verify it's deleted
        get_response = client.get(f"/api/v1/screenshot/{screenshot.id}")
        assert get_response.status_code == 404


class TestAnalyzeScreenshotAPI:
    """Tests for screenshot analysis endpoint."""

    def test_analyze_screenshot_not_found(self, client):
        """Test analyzing nonexistent screenshot."""
        response = client.post("/api/v1/screenshot/analyze", params={"screenshot_id": "nonexistent"})

        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


class TestHealthAndRoot:
    """Tests for health and root endpoints."""

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "InterviewCheater" in data["service"]

    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert "InterviewCheater API" in data["message"]
        assert "docs_url" in data

