#!/bin/bash
# Start all OPC UA services using Docker Compose

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
DOCKER_DIR="$APP_ROOT/docker"

echo "=== OPC UA Simulation System - Starting All Services ==="
echo ""

if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "✗ Docker Compose not found. Please install Docker Desktop or Docker Compose."
    exit 1
fi

if [ ! -f "$DOCKER_DIR/docker-compose.yml" ]; then
    echo "✗ docker-compose.yml not found in $DOCKER_DIR"
    exit 1
fi

cd "$APP_ROOT"
if [ ! -f .env ]; then
    echo "⚠ .env file not found. Creating from .env.example..."
    cp .env.example .env
    echo "✓ .env created (using defaults)"
fi

cd "$DOCKER_DIR"

echo "[1/3] Building Docker images..."
docker-compose build > /dev/null 2>&1 || docker compose build > /dev/null 2>&1
echo "✓ Docker images ready"

echo "[2/3] Starting services..."
docker-compose up -d 2>/dev/null || docker compose up -d
echo "✓ Services started"

echo "[3/3] Waiting for services to be ready..."
sleep 5

echo ""
echo "Service Status:"
docker-compose ps 2>/dev/null || docker compose ps

echo ""
echo "=== Services Started ==="
echo ""
echo "Dashboards:"
echo "  • Server:    http://localhost:8001"
echo "  • Historian: http://localhost:8002"
echo "  • CNC:       http://localhost:8003"
echo "  • PLC/IIoT:  http://localhost:8004"
echo ""
echo "Stop: ./Linux/scripts/stop-all.sh"
echo ""
