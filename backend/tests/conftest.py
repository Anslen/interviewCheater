"""Test configuration and fixtures."""

import base64
import io

import pytest
from app.core.database import Base, get_db
from app.main import create_app
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///test.db"

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for tests."""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    """Create test database tables."""
    Base.metadata.create_all(bind=engine)
    yield
    # Cleanup
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session():
    """Get database session for tests."""
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def app():
    """Create test application."""
    app = create_app()
    app.dependency_overrides[get_db] = override_get_db

    yield app

    # Cleanup
    app.dependency_overrides.clear()


@pytest.fixture
def client(app):
    """Create test client."""
    return TestClient(app)


# ==================== Test Image Fixtures ====================


@pytest.fixture
def sample_image():
    """Create a sample test image."""
    img = Image.new("RGB", (1920, 1080), color=(255, 255, 255))
    img_bytes = io.BytesIO()
    img.save(img_bytes, format="PNG")
    img_bytes.seek(0)
    return img_bytes


@pytest.fixture
def sample_image_base64():
    """Create a sample test image in base64."""
    img = Image.new("RGB", (1920, 1080), color=(255, 255, 255))
    img_bytes = io.BytesIO()
    img.save(img_bytes, format="PNG")
    img_bytes.seek(0)
    return base64.b64encode(img_bytes.getvalue()).decode("utf-8")


@pytest.fixture
def leetcode_problem_image():
    """Create a mock LeetCode problem screenshot."""
    img = Image.new("RGB", (1920, 1080), color=(255, 255, 255))
    img_bytes = io.BytesIO()
    img.save(img_bytes, format="PNG")
    img_bytes.seek(0)
    return img_bytes


@pytest.fixture
def leetcode_problem_image_base64():
    """Create a mock LeetCode problem screenshot in base64."""
    img = Image.new("RGB", (1920, 1080), color=(255, 255, 255))
    img_bytes = io.BytesIO()
    img.save(img_bytes, format="PNG")
    img_bytes.seek(0)
    return base64.b64encode(img_bytes.getvalue()).decode("utf-8")


# ==================== Test Data Fixtures ====================


@pytest.fixture
def test_user_id():
    """Test user ID."""
    return "test_user_123"


@pytest.fixture
def test_session_id():
    """Test session ID."""
    return "test_session_456"


@pytest.fixture
def mock_problem_info():
    """Mock extracted problem information."""
    return {
        "problem_title": "Two Sum",
        "problem_number": 1,
        "difficulty": "easy",
        "problem_text": "Given an array of integers nums and an integer target, return the indices of the two numbers that add up to target.",
        "examples": [
            "Input: nums = [2,7,11,15], target = 9\nOutput: [0,1]",
            "Input: nums = [3,2,4], target = 6\nOutput: [1,2]",
        ],
        "constraints": [
            "2 <= nums.length <= 10^4",
            "-10^9 <= nums[i] <= 10^9",
            "-10^9 <= target <= 10^9",
        ],
        "topics": ["Array", "Hash Table"],
        "confidence": 0.95,
        "extracted_text": "Given an array of integers nums and an integer target...",
    }


@pytest.fixture
def mock_solution():
    """Mock generated solution."""
    return {
        "approach": "Use a hash map to store the seen numbers.",
        "code_solution": """def twoSum(nums, target):
    seen = {}
    for i, num in enumerate(nums):
        complement = target - num
        if complement in seen:
            return [seen[complement], i]
        seen[num] = i
    return []""",
        "time_complexity": "O(n)",
        "space_complexity": "O(n)",
        "explanation": "We use a single pass with a hash map...",
    }
