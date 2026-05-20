#!/bin/bash
# Check status of all OPC UA services

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
DOCKER_DIR="$APP_ROOT/docker"

echo "=== OPC UA Simulation System - Service Status ==="
echo ""

cd "$DOCKER_DIR"

echo "Container Status:"
docker-compose ps 2>/dev/null || docker compose ps 2>/dev/null || {
    echo "✗ Docker Compose not available or services not running"
    exit 1
}

echo ""
echo "Dashboards:"
echo "  • http://localhost:8001 - Server"
echo "  • http://localhost:8002 - Historian"
echo "  • http://localhost:8003 - CNC"
echo "  • http://localhost:8004 - PLC/IIoT"
echo ""
echo "Logs:  cd docker && docker compose logs -f"
echo "Stop:  ./Linux/scripts/stop-all.sh"
echo ""
