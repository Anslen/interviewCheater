#!/bin/bash

# PostgreSQL Docker Setup Script

set -e

DB_CONTAINER="interviewcheater-db"
DB_USER="interviewcheater"
DB_PASSWORD="${POSTGRES_PASSWORD:-interviewcheater}"
DB_NAME="interviewcheater"
DB_PORT="${DB_PORT:-5432}"

echo "🐘 Setting up PostgreSQL with Docker..."

# Check if container already exists
if docker ps -a --format '{{.Names}}' | grep -q "^${DB_CONTAINER}$"; then
    echo "Container '$DB_CONTAINER' already exists."
    if docker ps --format '{{.Names}}' | grep -q "^${DB_CONTAINER}$"; then
        echo "✓ Container is already running."
    else
        echo "Starting existing container..."
        docker start "$DB_CONTAINER"
        sleep 2
        echo "✓ Container started."
    fi
else
    echo "Creating new PostgreSQL container..."
    docker run -d \
        --name "$DB_CONTAINER" \
        -e POSTGRES_USER="$DB_USER" \
        -e POSTGRES_PASSWORD="$DB_PASSWORD" \
        -e POSTGRES_DB="$DB_NAME" \
        -p "$DB_PORT:5432" \
        -v interviewcheater-postgres-data:/var/lib/postgresql/data \
        postgres:15-alpine
    
    echo "⏳ Waiting for PostgreSQL to be ready..."
    sleep 5
    echo "✓ PostgreSQL container created and started."
fi

echo ""
echo "PostgreSQL Connection Details:"
echo "  Host: localhost"
echo "  Port: $DB_PORT"
echo "  User: $DB_USER"
echo "  Password: $DB_PASSWORD"
echo "  Database: $DB_NAME"
echo ""
echo "Connection String:"
echo "  postgresql://$DB_USER:$DB_PASSWORD@localhost:$DB_PORT/$DB_NAME"
echo ""
echo "✓ PostgreSQL is ready!"
