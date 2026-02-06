#!/bin/bash
# Stop development infrastructure services
# Usage: ./scripts/dev-stop.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_ROOT"

echo "Stopping LINE Bot PoC development services..."
echo ""

docker compose -f docker-compose.dev.yml down

echo ""
echo "All services stopped."
echo ""
echo "To remove volumes (delete all data), run:"
echo "  docker compose -f docker-compose.dev.yml down -v"
echo ""
