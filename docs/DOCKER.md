# Docker Deployment Guide

## Overview

This guide covers deploying the OPC UA Simulation System using Docker and Docker Compose.

## Prerequisites

- Docker 20.10+
- Docker Compose 2.0+
- 4GB RAM minimum
- 2GB free disk space

## Building Images

### Build all services
```bash
docker-compose build
```

### Build specific service
```bash
docker-compose build opc-ua-server
docker-compose build plc-simulator
```

### Build with custom registry
```bash
docker-compose build --build-arg REGISTRY=myregistry.com opc-ua-server
```

## Running Services

### Start all services
```bash
docker-compose up -d
```

### Start specific services
```bash
docker-compose up -d opc-ua-server plc-simulator historian web-server
```

### View logs
```bash
docker-compose logs -f opc-ua-server
docker-compose logs -f --tail=100   # Last 100 lines
```

### Stop services
```bash
docker-compose down
docker-compose down -v   # Also remove volumes
```

## Service Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   Docker Network: opc-network              │
│                                                             │
│  ┌──────────────┐      ┌────────────────────────────────┐ │
│  │ opc-ua-server│◄────┤  Clients (4):                   │ │
│  │   (4840)     │     │  • plc-simulator               │ │
│  └──────────────┘     │  • controller-simulator         │ │
│         ▲             │  • cnc-simulator                │ │
│         │             │  • iiot-simulator               │ │
│  ┌──────┴───────────┐ └────────────────────────────────┘ │
│  │ historian (data) │                                     │
│  └──────────────────┘                                     │
│                                                             │
│  ┌────────────┬─────────────┬────────────┬───────────────┐ │
│  │ web-server │ web-historian│ web-cnc   │ web-plc-iiot  │ │
│  │  (8001)    │   (8002)     │  (8003)   │   (8004)      │ │
│  └────────────┴─────────────┴────────────┴───────────────┘ │
│         ▲           ▼                                       │
│         └──────Exposed Ports──────────────────────────────┘│
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## Port Mapping

| Service | Container Port | Host Port | Purpose |
|---------|----------------|-----------|---------|
| OPC UA Server | 4840 | 4840 | OPC UA Protocol |
| Web Server | 8001 | 8001 | Server Dashboard |
| Web Historian | 8002 | 8002 | Data Trends |
| Web CNC | 8003 | 8003 | Machine Control |
| Web PLC/IIoT | 8004 | 8004 | Sensor Dashboard |

## Volume Management

### List volumes
```bash
docker volume ls | grep historian
```

### Inspect volume
```bash
docker volume inspect historian-data
```

### Backup data
```bash
docker run --rm -v historian-data:/data -v $(pwd):/backup ubuntu tar czf /backup/historian-backup.tar.gz /data
```

### Restore data
```bash
docker run --rm -v historian-data:/data -v $(pwd):/backup ubuntu tar xzf /backup/historian-backup.tar.gz -C /
```

## Environment Variables

Create `.env` file in project root:

```env
# Server Configuration
OPC_SERVER_URL=opc.tcp://opc-ua-server:4840/freeopcua/server/
LOG_LEVEL=INFO

# Client Configuration
CLIENT_RETRY_MAX=5
CLIENT_RETRY_DELAY=2

# Web Configuration
WEB_HOST=0.0.0.0
WEB_CORS_ORIGIN=*

# Database
HISTORIAN_DB_PATH=/app/data/historian.db
HISTORIAN_COLLECTION_INTERVAL=1
```

Load with: `export $(cat .env | xargs)`

## Health Checks

Each service has built-in health checks:

```bash
docker ps  # Shows health status

# Check specific service
docker inspect --format='{{json .State.Health}}' opc-ua-server | jq

# Wait for healthy
docker-compose up --wait
```

## Networking

### Access from host
```bash
# Web dashboards
curl http://localhost:8001
curl http://localhost:8002

# Connect OPC UA client to server
opc.tcp://localhost:4840/freeopcua/server/
```

### Access between containers
```bash
# Inside a container
curl http://opc-ua-server:4840
opc.tcp://opc-ua-server:4840/freeopcua/server/
```

### Custom network
```bash
docker-compose -f docker-compose.custom.yml up
```

## Scaling Services

Run multiple instances of a simulator:

```bash
# Scale PLC simulators to 3 instances
docker-compose up -d --scale plc-simulator=3

# Check running instances
docker-compose ps
```

## Debugging

### Shell access
```bash
docker-compose exec opc-ua-server bash
docker-compose exec plc-simulator python
```

### View container stats
```bash
docker stats
```

### Check service connectivity
```bash
docker-compose exec plc-simulator ping opc-ua-server
```

### Logs with timestamps
```bash
docker-compose logs --timestamps
```

## Production Deployment

### Docker Swarm
```bash
docker stack deploy -c docker-compose.yml opc-simulation
```

### Kubernetes
```bash
kompose convert -f docker-compose.yml
kubectl apply -f ./
```

### Resource limits
```yaml
services:
  opc-ua-server:
    deploy:
      resources:
        limits:
          cpus: '1.0'
          memory: 1G
        reservations:
          cpus: '0.5'
          memory: 512M
```

## Performance Optimization

### Use multi-stage builds
Already implemented in Dockerfiles to reduce image size.

### Layer caching
```bash
# Build with cache
docker-compose build --build-arg BUILDKIT_INLINE_CACHE=1
```

### Image size reduction
```bash
# Check image sizes
docker images | grep opc

# Use slim variants (already done)
FROM python:3.11-slim
```

## Troubleshooting

### Services won't start
```bash
docker-compose logs
docker-compose down -v  # Clean restart
docker-compose up
```

### Network issues
```bash
docker network ls
docker network inspect opc-network
```

### Out of disk space
```bash
docker system prune -a
docker volume prune
```

### Port conflicts
```bash
# Check port usage
netstat -an | grep 4840
# Or change ports in docker-compose.yml
```

## Cleanup

### Stop all services
```bash
docker-compose down
```

### Remove all containers and volumes
```bash
docker-compose down -v
```

### Remove unused images
```bash
docker image prune -a
```

### System cleanup
```bash
docker system prune -a --volumes
```

## References

- Docker Documentation: https://docs.docker.com/
- Docker Compose: https://docs.docker.com/compose/
- Best Practices: https://docs.docker.com/develop/dev-best-practices/
