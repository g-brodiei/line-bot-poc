#!/bin/bash
# Start development environment (infrastructure + app)
# Usage: ./scripts/dev-start.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_ROOT"

# Check if setup was done
if [ ! -d "venv" ]; then
    echo "ERROR: Virtual environment not found!"
    echo ""
    echo "Run the setup script first:"
    echo "  ./scripts/dev-setup.sh"
    echo ""
    exit 1
fi

if [ ! -f ".env" ]; then
    echo "ERROR: .env file not found!"
    echo ""
    echo "Run the setup script first:"
    echo "  ./scripts/dev-setup.sh"
    echo ""
    exit 1
fi

echo "Starting LINE Bot PoC development environment..."
echo ""

# Activate virtual environment
source venv/bin/activate

# Start Docker services
echo "Starting Docker services (PostgreSQL)..."
docker compose -f docker-compose.dev.yml up -d

# Wait for PostgreSQL to be healthy
echo ""
echo "Waiting for PostgreSQL to be ready..."
MAX_RETRIES=30
RETRY_COUNT=0
until docker exec line_bot_poc_db pg_isready -U postgres -d line_bot_poc > /dev/null 2>&1; do
    RETRY_COUNT=$((RETRY_COUNT + 1))
    if [ $RETRY_COUNT -ge $MAX_RETRIES ]; then
        echo "ERROR: PostgreSQL failed to start after $MAX_RETRIES attempts"
        exit 1
    fi
    echo "   Waiting for PostgreSQL... ($RETRY_COUNT/$MAX_RETRIES)"
    sleep 2
done
echo "PostgreSQL is ready!"

# Load environment variables
set -a
source .env
set +a

# Set defaults for local development
export DATABASE_URL="${DATABASE_URL:-postgresql+asyncpg://postgres:postgres@localhost:5433/line_bot_poc}"

# Run database migrations
echo ""
echo "Running database migrations..."
alembic upgrade head && echo "Migrations complete!" || echo "Migration failed (check errors above)"

# Print status and start app
echo ""
echo "================================================================"
echo "Infrastructure ready! Starting FastAPI server..."
echo "================================================================"
echo ""
echo "Services:"
echo "  PostgreSQL: localhost:5433"
echo ""
echo "App:"
echo "  Server:     http://localhost:8001"
echo "  API docs:   http://localhost:8001/docs"
echo "  Health:     http://localhost:8001/health"
echo ""
echo "Press Ctrl+C to stop the server"
echo "(Run ./scripts/dev-stop.sh to stop Docker services)"
echo ""

# Run the FastAPI app
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
