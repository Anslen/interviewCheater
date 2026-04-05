# InterviewCheater Backend - Screenshot & Problem Solving Module

## Overview

This is the AI-powered backend service for screenshot analysis and LeetCode problem solving. It provides REST APIs to:

1. **Capture Screenshots** - Save interview screenshots
2. **Analyze Problems** - Use Vision AI (GPT-4V) to recognize LeetCode problems
3. **Generate Solutions** - Use LLM to generate optimized solutions with explanations
4. **Store Results** - Persist all data in a database for audit and review

## Project Structure

```
backend/
├── app/
│   ├── core/              # Configuration, database, logging
│   │   ├── config.py      # Settings management
│   │   ├── database.py    # SQLAlchemy setup
│   │   └── logging.py     # Logging configuration
│   ├── models/            # SQLAlchemy ORM models
│   │   └── problem.py     # Screenshot, Problem, Solution models
│   ├── schemas/           # Pydantic request/response models
│   │   └── problem.py     # API request/response schemas
│   ├── services/          # Business logic layer
│   │   ├── ai_service.py       # Vision AI and LLM integration
│   │   └── problem_service.py  # Database operations
│   ├── api/               # API route handlers
│   │   └── screenshot.py  # Screenshot and analysis endpoints
│   └── main.py            # FastAPI application factory
├── tests/
│   ├── conftest.py        # Test configuration and fixtures
│   ├── test_services.py   # Unit tests for services
│   └── test_api.py        # Integration tests for API
├── requirements.txt       # Python dependencies
├── pytest.ini             # Pytest configuration
├── run.py                 # Development server launcher
└── README.md              # This file
```

## Setup & Installation

### 1. Create Virtual Environment

```bash
# Linux/Mac
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

```bash
# Copy example to .env
cp .env.example .env

# Edit .env and add your OpenAI API key
OPENAI_API_KEY=sk-your_key_here
```

### 4. Create Database

```bash
# Database is automatically created on first run with SQLite
# For PostgreSQL, set DATABASE_URL in .env and run migrations
```

## Running the Application

### Development Server

```bash
python run.py
```

Server runs on `http://localhost:8000`

### API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Screenshot Management

#### Capture Screenshot
```bash
POST /api/v1/screenshot/capture
Content-Type: multipart/form-data

Parameters:
- file: Image file (PNG, JPG, etc.)
- user_id: User identifier (string)
- session_id: Interview session identifier (string)

Response:
{
    "id": "uuid",
    "user_id": "user123",
    "session_id": "session456",
    "image_path": "/uploads/image.png",
    "image_size": 5000,
    "captured_at": "2026-04-04T10:30:00Z",
    "created_at": "2026-04-04T10:30:00Z"
}
```

#### Get Screenshot
```bash
GET /api/v1/screenshot/{screenshot_id}

Response: Screenshot object (see above)
```

#### Delete Screenshot
```bash
DELETE /api/v1/screenshot/{screenshot_id}

Response:
{
    "status": "success",
    "message": "Screenshot ... deleted"
}
```

### Problem Analysis & Solution

#### Analyze Screenshot (Vision AI + Solution Generation)
```bash
POST /api/v1/screenshot/analyze
Content-Type: application/json

Request Body:
{
    "screenshot_id": "uuid",
    "ai_model": "gpt-4-vision-preview"  # optional
}

Response:
{
    "status": "success",
    "screenshot_id": "uuid",
    "problem_id": "uuid",
    "problem": {
        "id": "uuid",
        "screenshot_id": "uuid",
        "problem_title": "Two Sum",
        "problem_number": 1,
        "recognized_text": "Given an array of integers...",
        "problem_type": "coding",
        "difficulty": "easy",
        "language": "english",
        "confidence_score": 0.95,
        "created_at": "2026-04-04T10:30:00Z"
    },
    "solution": {
        "id": "uuid",
        "problem_id": "uuid",
        "ai_model": "gpt-4-vision-preview",
        "approach": "Use a hash map to store seen numbers...",
        "explanation": "We iterate once through the array...",
        "code_solution": "def twoSum(nums, target):\n    seen = {}\n    ...",
        "code_language": "python",
        "time_complexity": "O(n)",
        "space_complexity": "O(n)",
        "confidence_score": 0.95,
        "created_at": "2026-04-04T10:30:00Z"
    }
}
```

#### Get Problem Details
```bash
GET /api/v1/screenshot/problem/{problem_id}

Response: Problem object (see above)
```

#### Get Solution Details
```bash
GET /api/v1/screenshot/solution/{solution_id}

Response: Solution object (see above)
```

## Testing

### Run All Tests

```bash
# Run all tests with coverage
pytest -v --cov=app --cov-report=html

# Run only unit tests
pytest -v tests/test_services.py

# Run only API tests
pytest -v tests/test_api.py

# Run with specific marker
pytest -v -m "not asyncio"
```

### Test Coverage

Current test coverage includes:

- **Unit Tests** (`test_services.py`):
  - ScreenshotService: Create, retrieve, delete operations
  - ProblemService: Create, retrieve, update operations
  - SolutionService: Create, retrieve operations
  - VisionAIService: Initialization and prompt generation
  - ProblemAnalyzerService: Text parsing fallback

- **Integration Tests** (`test_api.py`):
  - Screenshot capture with file upload
  - Problem retrieval and validation
  - Solution retrieval
  - Analysis endpoint with mocked AI services
  - Caching behavior verification
  - Error handling for invalid inputs

### Example Test Run

```bash
pytest -v tests/test_services.py::TestScreenshotService::test_create_screenshot
```

## Development Notes

### Key Services

1. **VisionAIService**: Analyzes images using OpenAI's GPT-4V API
   - Extracts problem text and metadata from screenshots
   - Returns structured JSON with problem information

2. **LLMService**: Generates solutions using text-based LLM
   - Takes problem description and generates solution code
   - Analyzes complexity and provides explanations

3. **ProblemAnalyzerService**: Orchestrates vision and LLM services
   - Handles image-to-problem conversion
   - Integrates with both Vision AI and solution generation

4. **Database Services**: Handle all CRUD operations
   - ScreenshotService: Screenshot persistence
   - ProblemService: Problem metadata storage
   - SolutionService: Solution caching

### Database Schema

**Screenshots Table**
```sql
CREATE TABLE screenshots (
    id UUID PRIMARY KEY,
    user_id VARCHAR NOT NULL,
    session_id VARCHAR NOT NULL,
    image_path VARCHAR NOT NULL,
    image_size INTEGER,
    image_base64 TEXT,  -- For testing
    captured_at TIMESTAMP,
    created_at TIMESTAMP
);
```

**Problems Table**
```sql
CREATE TABLE problems (
    id UUID PRIMARY KEY,
    screenshot_id UUID FOREIGN KEY,
    problem_title VARCHAR NOT NULL,
    recognized_text TEXT,
    problem_type VARCHAR DEFAULT 'coding',
    difficulty VARCHAR,
    problem_number INTEGER,
    problem_url VARCHAR,
    confidence_score FLOAT,
    extracted_metadata JSON,
    created_at TIMESTAMP
);
```

**Solutions Table**
```sql
CREATE TABLE solutions (
    id UUID PRIMARY KEY,
    problem_id UUID FOREIGN KEY,
    ai_model VARCHAR,
    approach TEXT,
    explanation TEXT,
    code_solution TEXT,
    code_language VARCHAR DEFAULT 'python',
    time_complexity VARCHAR,
    space_complexity VARCHAR,
    confidence_score FLOAT,
    raw_response JSON,
    created_at TIMESTAMP
);
```

## Troubleshooting

### OpenAI API Errors

If you get "OpenAI API key not configured":
1. Check that `OPENAI_API_KEY` is set in `.env`
2. Verify the key is valid on https://platform.openai.com/account/api-keys
3. Check API quota and billing

### Database Errors

For SQLite (default):
- Delete `test.db` to reset database
- Check file permissions in uploads directory

For PostgreSQL:
- Verify connection string in `DATABASE_URL`
- Ensure PostgreSQL service is running
- Create database: `createdb interviewcheater`

### Image Upload Errors

- Maximum file size: 10MB (configurable in `.env`)
- Supported formats: PNG, JPG, JPEG, GIF, BMP
- Check file is not corrupted before upload

## Future Enhancements

- [ ] Support for multiple programming languages in solutions
- [ ] Caching of analysis results with Redis
- [ ] Async image processing with Celery
- [ ] Support for handwritten problem images (OCR)
- [ ] Integration with LeetCode API for problem metadata
- [ ] Multi-language support for problem descriptions
- [ ] Detailed code explanation with inline comments
- [ ] Alternative solutions comparison

## Contributing

1. Create a feature branch: `git checkout -b feature/your-feature`
2. Write tests for new functionality
3. Ensure all tests pass: `pytest -v`
4. Submit a pull request

## License

MIT License - See LICENSE file for details

## Support

For issues or questions:
- Check existing issues on GitHub
- Review API documentation at `/docs` endpoint
- Check logs in `logs/app.log`
