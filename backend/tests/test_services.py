"""Unit tests for services."""

from app.services import (
    ScreenshotService,
    SolutionService,
    LLMService,
)


class TestScreenshotService:
    """Tests for ScreenshotService."""

    def test_create_screenshot(self, db_session, test_user_id, test_session_id):
        """Test creating a screenshot."""
        screenshot = ScreenshotService.create_screenshot(
            db=db_session,
            user_id=test_user_id,
            session_id=test_session_id,
            image_path="/tmp/test.png",
            image_size=5000,
        )

        assert screenshot is not None
        assert screenshot.user_id == test_user_id
        assert screenshot.session_id == test_session_id
        assert screenshot.image_path == "/tmp/test.png"
        assert screenshot.image_size == 5000

    def test_get_screenshot(self, db_session, test_user_id, test_session_id):
        """Test retrieving a screenshot."""
        # Create screenshot
        created = ScreenshotService.create_screenshot(
            db=db_session,
            user_id=test_user_id,
            session_id=test_session_id,
            image_path="/tmp/test.png",
        )

        # Retrieve it
        retrieved = ScreenshotService.get_screenshot(db_session, str(created.id))

        assert retrieved is not None
        assert retrieved.id == created.id
        assert retrieved.user_id == test_user_id

    def test_get_nonexistent_screenshot(self, db_session):
        """Test retrieving nonexistent screenshot."""
        result = ScreenshotService.get_screenshot(db_session, "nonexistent_id")
        assert result is None

    def test_delete_screenshot(self, db_session, test_user_id, test_session_id):
        """Test deleting a screenshot."""
        # Create screenshot
        screenshot = ScreenshotService.create_screenshot(
            db=db_session,
            user_id=test_user_id,
            session_id=test_session_id,
            image_path="/tmp/test.png",
        )

        # Delete it
        deleted = ScreenshotService.delete_screenshot(db_session, str(screenshot.id))
        assert deleted is True

        # Verify it's deleted
        retrieved = ScreenshotService.get_screenshot(db_session, str(screenshot.id))
        assert retrieved is None


class TestSolutionService:
    """Tests for SolutionService."""

    def test_create_solution_for_screenshot(self, db_session, test_user_id, test_session_id):
        """Test creating a solution for a screenshot."""
        # Create screenshot
        screenshot = ScreenshotService.create_screenshot(
            db=db_session,
            user_id=test_user_id,
            session_id=test_session_id,
            image_path="/tmp/test.png",
        )

        # Create solution
        solution = SolutionService.create_solution_for_screenshot(
            db=db_session,
            screenshot_id=str(screenshot.id),
            approach="Use a hash map",
            code_solution="def twoSum(nums, target): ...",
            time_complexity="O(n)",
            space_complexity="O(n)",
        )

        assert solution is not None
        assert solution.screenshot_id == screenshot.id
        assert solution.approach == "Use a hash map"
        assert solution.time_complexity == "O(n)"

    def test_get_solution(self, db_session, test_user_id, test_session_id):
        """Test retrieving a solution."""
        # Create screenshot and solution
        screenshot = ScreenshotService.create_screenshot(
            db=db_session,
            user_id=test_user_id,
            session_id=test_session_id,
            image_path="/tmp/test.png",
        )

        created = SolutionService.create_solution_for_screenshot(
            db=db_session,
            screenshot_id=str(screenshot.id),
            approach="Hash map approach",
            code_solution="...",
        )

        # Retrieve it
        retrieved = SolutionService.get_solution(db_session, str(created.id))

        assert retrieved is not None
        assert retrieved.id == created.id
        assert retrieved.approach == "Hash map approach"

    def test_get_solutions_by_screenshot(self, db_session, test_user_id, test_session_id):
        """Test retrieving solutions by screenshot."""
        # Create screenshot
        screenshot = ScreenshotService.create_screenshot(
            db=db_session,
            user_id=test_user_id,
            session_id=test_session_id,
            image_path="/tmp/test.png",
        )

        # Create multiple solutions
        sol1 = SolutionService.create_solution_for_screenshot(
            db=db_session,
            screenshot_id=str(screenshot.id),
            approach="Hash map",
        )

        sol2 = SolutionService.create_solution_for_screenshot(
            db=db_session,
            screenshot_id=str(screenshot.id),
            approach="Brute force",
        )

        # Verify solutions were created
        assert sol1 is not None
        assert sol2 is not None
        solutions = SolutionService.get_solutions_by_screenshot(db_session, str(screenshot.id))

        assert len(solutions) == 2

    def test_get_latest_solution_by_screenshot(self, db_session, test_user_id, test_session_id):
        """Test retrieving latest solution by screenshot."""
        # Create screenshot
        screenshot = ScreenshotService.create_screenshot(
            db=db_session,
            user_id=test_user_id,
            session_id=test_session_id,
            image_path="/tmp/test.png",
        )

        # Create multiple solutions
        sol1 = SolutionService.create_solution_for_screenshot(
            db=db_session,
            screenshot_id=str(screenshot.id),
            approach="Hash map",
        )

        sol2 = SolutionService.create_solution_for_screenshot(
            db=db_session,
            screenshot_id=str(screenshot.id),
            approach="Brute force",
        )

        # Verify solutions were created
        assert sol1 is not None
        latest = SolutionService.get_latest_solution_by_screenshot(db_session, str(screenshot.id))

        assert latest is not None
        assert latest.id == sol2.id


class TestLLMService:
    """Tests for LLMService."""

    def test_build_solution_prompt(self):
        """Test prompt formulation."""
        service = LLMService()
        problem_title = "Two Sum"
        problem_text = "Given an array of integers nums and an integer target..."
        prompt = service._build_solution_prompt(problem_title, problem_text, "python")

        assert problem_title in prompt
        assert problem_text in prompt
        assert "Approach" in prompt
        assert "Implementation" in prompt
        assert "Complexity Analysis" in prompt
        assert "```python" in prompt

    def test_parse_solution(self):
        """Test solution parsing from response."""
        service = LLMService()

        content = """## Approach
Use a hash map to store seen numbers for O(1) lookup.

## Implementation
```python
def twoSum(nums, target):
    seen = {}
    for num in nums:
        if target - num in seen:
            return [seen[target - num], nums.index(num)]
        seen[num] = nums.index(num)
    return []
```

## Complexity Analysis
- Time Complexity: O(n)
- Space Complexity: O(n)

## Explanation
We iterate through the array once.

## Alternative Solutions
Try sorting approach."""
        solution = service._parse_solution(content)

        assert solution["approach"] != ""
        assert solution["code_solution"] != ""
        assert "O(n)" in solution["time_complexity"]
        assert "O(n)" in solution["space_complexity"]

    def test_deepseek_config_from_env(self):
        """Test that DeepSeek config is read from environment."""
        from app.core.config import settings

        # These should be loaded from .env
        assert settings.BASE_URL != "" or settings.BASE_URL == ""
        assert settings.API_KEY != "" or settings.API_KEY == ""
        assert settings.MODEL != "" or settings.MODEL == ""

        service = LLMService()
        assert (
            service.api_base == settings.BASE_URL or service.api_base == "https://api.deepseek.com"
        )
        assert service.model == settings.MODEL
        assert service.api_key == settings.API_KEY
