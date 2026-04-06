# Copyright (c) 2026 Anslen
# Licensed under the MIT License. See LICENSE file in the project root for full license information.

import logging

from app.core.config import settings
from sqlalchemy import create_engine, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool

logger = logging.getLogger(__name__)

# Determine if using PostgreSQL
is_postgresql = "postgresql" in settings.DATABASE_URL

# Create SQLAlchemy engine with appropriate settings
engine_kwargs = {
    "echo": False,  # Set to True for SQL debugging
}

# PostgreSQL specific settings
if is_postgresql:
    # Use connection pooling for PostgreSQL
    engine_kwargs.update(
        {
            "pool_pre_ping": True,  # Verify connections before using
            "pool_size": 10,
            "max_overflow": 20,
        }
    )
else:
    # SQLite specific settings
    engine_kwargs["connect_args"] = {"check_same_thread": False}
    engine_kwargs["poolclass"] = NullPool

engine = create_engine(settings.DATABASE_URL, **engine_kwargs)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create base class for models
Base = declarative_base()


@event.listens_for(engine, "connect")
def receive_connect(dbapi_conn, connection_record):
    """Handle connection events."""
    if is_postgresql:
        # Enable UUID support for PostgreSQL
        try:
            dbapi_conn.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')
        except Exception as e:
            logger.debug(f"UUID extension already exists or could not be created: {e}")


def init_db():
    """Initialize database - create all tables."""
    Base.metadata.create_all(bind=engine)
    logger.info("Database initialized successfully")


def get_db() -> Session:
    """Dependency to get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
