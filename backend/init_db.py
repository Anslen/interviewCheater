"""Database initialization script."""

import logging
import sys
from pathlib import Path

# Add backend to path so we can import app
sys.path.insert(0, str(Path(__file__).parent))

from app.core.database import engine, init_db  # noqa: E402
from app.models.problem import Screenshot, Solution  # noqa: E402, F401

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    """Initialize the database."""
    try:
        logger.info("Starting database initialization...")
        logger.info(f"Using database: {engine.url}")

        # Create all tables
        init_db()

        logger.info("✓ Database initialized successfully!")
        logger.info("✓ Tables created:")
        logger.info("  - screenshots")
        logger.info("  - solutions")

        return 0
    except Exception as e:
        logger.error(f"✗ Database initialization failed: {str(e)}")
        import traceback

        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
