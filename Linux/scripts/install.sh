#!/bin/bash
# Install Node.js dependencies and Python packages for OPC UA Simulation System

set -e

echo "=== OPC UA Simulation System - Installation ==="
echo ""

# Check Python version
echo "[1/5] Checking Python installation..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Found Python $python_version"

# Check pip
echo "[2/5] Checking pip installation..."
pip3 --version > /dev/null 2>&1 || { echo "✗ pip3 not found"; exit 1; }
echo "✓ pip3 is available"

# Install Python dependencies
echo "[3/5] Installing Python dependencies..."
pip3 install --upgrade pip setuptools wheel > /dev/null 2>&1
pip3 install -r requirements.txt
echo "✓ Python dependencies installed"

# Check Docker
echo "[4/5] Checking Docker installation..."
docker --version > /dev/null 2>&1 || { echo "⚠ Docker not found (optional for containerization)"; }
docker-compose --version > /dev/null 2>&1 || { echo "⚠ Docker Compose not found (optional for orchestration)"; }
echo "✓ Docker checks completed"

# Create .env file if not exists
echo "[5/5] Configuring environment..."
if [ ! -f .env ]; then
    echo "Creating .env from .env.example..."
    cp .env.example .env
    echo "✓ .env created (please edit with your settings)"
else
    echo "✓ .env already exists"
fi

echo ""
echo "=== Installation Complete ==="
echo ""
echo "Next steps:"
echo "  1. Edit .env with your configuration"
echo "  2. Run: ./Linux/scripts/start-all.sh"
echo "  3. Access dashboards at http://localhost:8001-8005"
echo ""
