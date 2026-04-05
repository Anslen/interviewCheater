# PostgreSQL Database Setup Guide

## Overview

The InterviewCheater project is now configured to use **PostgreSQL** for data persistence. This guide explains how to set up and manage the database.

## Quick Start

### 1. Start PostgreSQL with Docker

```bash
cd backend
bash setup_postgres.sh
```

This script will:
- Create a PostgreSQL 15 container named `interviewcheater-db`
- Set up database: `interviewcheater`
- Create user: `interviewcheater` with password: `interviewcheater`
- Expose port `5432` on localhost

### 2. Initialize Database Tables

```bash
cd backend
python init_db.py
```

This creates the required tables:
- `screenshots` - For storing uploaded screenshot records
- `solutions` - For storing AI-generated solutions

## Database Schema

### Screenshots Table
```sql
CREATE TABLE screenshots (
    id UUID PRIMARY KEY,
    user_id VARCHAR NOT NULL,
    session_id VARCHAR NOT NULL,
    image_path VARCHAR NOT NULL,
    image_size INTEGER,
    image_base64 TEXT,
    captured_at TIMESTAMP,
    created_at TIMESTAMP,
    INDEX: (session_id, user_id)
);
```

### Solutions Table
```sql
CREATE TABLE solutions (
    id UUID PRIMARY KEY,
    screenshot_id UUID NOT NULL UNIQUE,
    approach TEXT,
    explanation TEXT,
    code_solution TEXT,
    code_language VARCHAR DEFAULT 'python',
    time_complexity VARCHAR,
    space_complexity VARCHAR,
    raw_response JSON,
    created_at TIMESTAMP,
    FOREIGN KEY (screenshot_id) REFERENCES screenshots(id) ON DELETE CASCADE
);
```

## Connection Details

### Local Connection (Default)
```
Host: localhost
Port: 5432
User: interviewcheater
Password: interviewcheater
Database: interviewcheater
Connection String: postgresql://interviewcheater:interviewcheater@localhost:5432/interviewcheater
```

### Docker Compose Connection
```
Host: db (container name)
Port: 5432
Connection String: postgresql://interviewcheater:interviewcheater@db:5432/interviewcheater
```

## Configuration

### Update .env

The `.env` file should contain the database URL:

```bash
# For local PostgreSQL
DATABASE_URL=postgresql://interviewcheater:interviewcheater@localhost:5432/interviewcheater

# For Docker Compose
DATABASE_URL=postgresql://interviewcheater:interviewcheater@db:5432/interviewcheater
```

### Change Database Credentials (Optional)

When running `setup_postgres.sh`, you can override the password:

```bash
POSTGRES_PASSWORD=your_secure_password bash setup_postgres.sh
```

Update `.env` to match:
```
DATABASE_URL=postgresql://interviewcheater:your_secure_password@localhost:5432/interviewcheater
```

## Running the Application

### Development (Direct)

```bash
cd backend

# Install dependencies (if not already done)
pip install -r requirements.txt

# Run the application
python run.py
```

The API will be available at `http://localhost:8000`

### Docker Compose

```bash
cd backend

# Start with Docker Compose (uses PostgreSQL automatically)
docker-compose up --build
```

## Troubleshooting

### Database Connection Failed

1. **Check PostgreSQL is running:**
   ```bash
   docker ps | grep interviewcheater-db
   ```

2. **Check connection details in .env:**
   ```bash
   cat .env | grep DATABASE_URL
   ```

3. **Test connection manually:**
   ```bash
   psql -h localhost -p 5432 -U interviewcheater -d interviewcheater
   ```

### Reinitialize Database

To drop and recreate all tables:

```bash
cd backend
python -c "
from app.core.database import Base, engine
Base.metadata.drop_all(bind=engine)
print('✓ All tables dropped')
" && python init_db.py
```

### View Database Contents

```bash
psql -h localhost -p 5432 -U interviewcheater -d interviewcheater

# Inside psql:
\dt                          # List all tables
\d screenshots              # Describe screenshots table
\d solutions                # Describe solutions table
SELECT * FROM screenshots;  # View all screenshots
SELECT * FROM solutions;    # View all solutions
```

## Database Migrations

Currently, the project uses SQLAlchemy's `create_all()` for schema creation. For production use with schema migrations, consider using Alembic:

```bash
# Install Alembic
pip install alembic

# Initialize Alembic
alembic init alembic

# Create initial migration
alembic revision --autogenerate -m "Initial migration"

# Apply migrations
alembic upgrade head
```

## Performance Tuning

For production environments, consider these PostgreSQL optimizations:

1. **Connection Pooling** - Already configured with `pool_size=10`, `max_overflow=20`
2. **Connection Verification** - Enabled with `pool_pre_ping=True`
3. **Indexes** - Add indexes on frequently queried columns:
   ```sql
   CREATE INDEX idx_screenshots_session ON screenshots(session_id);
   CREATE INDEX idx_screenshots_user ON screenshots(user_id);
   CREATE INDEX idx_solutions_screenshot ON solutions(screenshot_id);
   ```

## Backup and Restore

### Backup Database

```bash
# Using pg_dump
pg_dump -h localhost -U interviewcheater -d interviewcheater > backup.sql

# Or via Docker
docker exec interviewcheater-db pg_dump -U interviewcheater -d interviewcheater > backup.sql
```

### Restore Database

```bash
# Drop and recreate database
psql -h localhost -U interviewcheater -d postgres -c "DROP DATABASE interviewcheater;"
psql -h localhost -U interviewcheater -d postgres -c "CREATE DATABASE interviewcheater;"

# Restore from backup
psql -h localhost -U interviewcheater -d interviewcheater < backup.sql
```

## Environment Variables

### Required
- `DATABASE_URL` - PostgreSQL connection string

### Optional
- `POSTGRES_PASSWORD` - Password for postgres user (when running setup_postgres.sh)

## Next Steps

1. ✅ PostgreSQL is set up and running
2. ✅ Database tables are created
3. ✅ Application can connect to database
4. Start the application: `python run.py`
5. Test API endpoints: `http://localhost:8000/docs`

## Additional Resources

- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [SQLAlchemy PostgreSQL Support](https://docs.sqlalchemy.org/en/20/dialects/postgresql.html)
- [Docker PostgreSQL Image](https://hub.docker.com/_/postgres)
