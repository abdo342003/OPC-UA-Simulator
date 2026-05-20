#!/bin/bash
# Stop all OPC UA services

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
DOCKER_DIR="$APP_ROOT/docker"

echo "=== OPC UA Simulation System - Stopping All Services ==="
echo ""

cd "$DOCKER_DIR"

echo "[1/2] Stopping containers..."
docker-compose down > /dev/null 2>&1 || docker compose down > /dev/null 2>&1
echo "✓ Containers stopped"

echo ""
echo "=== Services Stopped ==="
echo "Restart: ./Linux/scripts/start-all.sh"
echo ""
