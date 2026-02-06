#!/bin/bash
# One-time development environment setup
# Run this once when you first clone the project
#
# Usage: ./scripts/dev-setup.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_ROOT"

echo "Setting up LINE Bot PoC development environment..."
echo ""

# Step 1: Check Python
echo "1. Checking Python..."
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
else
    echo "ERROR: Python not found! Please install Python 3.10+"
    exit 1
fi
echo "   Found: $($PYTHON_CMD --version)"

# Step 2: Create virtual environment
echo ""
echo "2. Setting up virtual environment..."
if [ -d "venv" ]; then
    echo "   Virtual environment already exists"
else
    $PYTHON_CMD -m venv venv
    echo "   Created virtual environment"
fi

# Activate venv
source venv/bin/activate
echo "   Activated: $VIRTUAL_ENV"

# Step 3: Install dependencies
echo ""
echo "3. Installing dependencies..."
pip install --upgrade pip -q
pip install -r requirements-dev.txt
echo "   Dependencies installed"

# Step 4: Setup .env file
echo ""
echo "4. Setting up environment configuration..."
if [ -f .env ]; then
    echo "   .env file already exists"
else
    cp .env.example .env
    echo "   Created .env from .env.example"
    echo ""
    echo "   IMPORTANT: Edit .env and add your LINE credentials:"
    echo "      - LINE_CHANNEL_ID"
    echo "      - LINE_CHANNEL_SECRET"
    echo "      - LINE_CHANNEL_ACCESS_TOKEN"
fi

# Step 5: Check Docker (optional)
echo ""
echo "5. Checking Docker (optional, needed for database)..."
if command -v docker &> /dev/null; then
    echo "   Docker is installed"
    if docker info &> /dev/null; then
        echo "   Docker daemon is running"
    else
        echo "   Docker daemon is not running. Start it if you want database support."
    fi
else
    echo "   Docker not found. The bot works without it (no message logging)."
fi

echo ""
echo "================================================================"
echo "Setup complete!"
echo "================================================================"
echo ""
echo "Next steps:"
echo ""
echo "  1. Edit .env with your LINE credentials"
echo ""
echo "  2. Start the app (no database needed):"
echo "     source venv/bin/activate"
echo "     uvicorn app.main:app --reload --port 8001"
echo ""
echo "  3. (Optional) Start with database:"
echo "     ./scripts/dev-start.sh"
echo ""
echo "  4. (Optional) For LINE webhook testing:"
echo "     ./scripts/dev-ngrok.sh"
echo ""
