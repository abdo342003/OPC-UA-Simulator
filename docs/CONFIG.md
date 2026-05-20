# Configuration Guide

## Overview

The OPC UA Simulation System uses a centralized configuration management system based on environment variables, `.env` files, and Python configuration objects.

## Configuration Files

### `.env` File
Local environment variables (not committed to git).

```bash
cp .env.example .env
# Edit .env with your values
```

### `.env.example`
Example configuration template with all available options.

### `config.py`
Python module that loads and validates configuration from environment variables.

### `pyproject.toml`
Python project configuration and dependencies.

## Loading Configuration

### Python Code
```python
from config import config, server_config, client_config

# Access configuration
print(config.environment)
print(server_config.url)
print(client_config.max_retries)

# Get full configuration as dict
config_dict = config.to_dict()
```

### Command Line
```bash
# Display current configuration
python config.py

# Check with custom values
OPC_SERVER_HOST=192.168.1.1 python config.py
```

## Configuration Sections

### OPC UA Server
```env
OPC_SERVER_URL=opc.tcp://localhost:4840/freeopcua/server/
OPC_SERVER_HOST=0.0.0.0
OPC_SERVER_PORT=4840
OPC_NAMESPACE_PREFIX=urn:simulation
OPC_SECURITY_POLICY=NoSecurity
OPC_SESSION_TIMEOUT=30000
```

**Reference:**
- `HOST`: Network interface to bind to (0.0.0.0 = all interfaces)
- `PORT`: TCP port for OPC UA server
- `NAMESPACE_PREFIX`: Prefix for OPC UA namespaces
- `SECURITY_POLICY`: Security policy (NoSecurity, Basic128Rsa15, etc.)
- `SESSION_TIMEOUT`: Milliseconds before session timeout

### Client Configuration
```env
CLIENT_MAX_RETRIES=5
CLIENT_RETRY_DELAY=2.0
CLIENT_MAX_RETRY_DELAY=30.0
CLIENT_TIMEOUT=15
CLIENT_HEALTH_CHECK_INTERVAL=30
```

**Reference:**
- `MAX_RETRIES`: Number of connection retry attempts
- `RETRY_DELAY`: Initial retry delay in seconds (exponential backoff)
- `MAX_RETRY_DELAY`: Maximum retry delay cap
- `TIMEOUT`: Connection timeout in seconds
- `HEALTH_CHECK_INTERVAL`: Health check frequency in seconds

### Historian Configuration
```env
HISTORIAN_DB_PATH=./historian.db
HISTORIAN_COLLECTION_INTERVAL=1
HISTORIAN_BATCH_SIZE=100
HISTORIAN_RETENTION_DAYS=90
```

**Reference:**
- `DB_PATH`: SQLite database file location
- `COLLECTION_INTERVAL`: Data collection interval in seconds
- `BATCH_SIZE`: Batch size for database writes
- `RETENTION_DAYS`: Days to retain historical data

### Web API Configuration
```env
WEB_HOST=0.0.0.0
WEB_API_PORT=8001
WEB_CORS_ALLOWED_ORIGINS=["http://localhost:3000"]
WEB_API_TITLE=OPC UA Simulation Server
WEB_API_VERSION=1.0.0
WEB_API_DEBUG=False
```

**Reference:**
- `HOST`: Web API bind address
- `PORT`: Web API port
- `CORS_ORIGINS`: CORS allowed origins (JSON list)
- `DEBUG`: Enable debug mode

### Logging Configuration
```env
LOG_LEVEL=INFO
LOG_FORMAT=%(asctime)s - %(name)s - %(levelname)s - %(message)s
LOG_FILE_PATH=./logs/simulation.log
LOG_MAX_BYTES=10485760
LOG_BACKUP_COUNT=5
LOG_TO_FILE=True
LOG_TO_CONSOLE=True
```

**Reference:**
- `LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- `FILE_PATH`: Log file location
- `MAX_BYTES`: Max log file size before rotation (bytes)
- `BACKUP_COUNT`: Number of backup log files to keep

### Simulation Parameters
```env
SIM_PLC_CYCLE_TIME=2.0
SIM_CONTROLLER_CYCLE_TIME=2.0
SIM_CNC_CYCLE_TIME=1.0
SIM_IIOT_CYCLE_TIME=2.0
SIM_PID_KP=1.0
SIM_PID_KI=0.1
SIM_PID_KD=0.05
```

**Reference:**
- `CYCLE_TIME`: Simulation cycle time in seconds
- `PID_K*`: PID controller coefficients (proportional, integral, derivative)

### Feature Flags
```env
FEATURE_HISTORIAN_ENABLED=True
FEATURE_WEB_DASHBOARDS_ENABLED=True
FEATURE_ALARMS_ENABLED=True
FEATURE_TRENDING_ENABLED=True
```

**Reference:**
Enable/disable system features independently.

### Application Environment
```env
ENVIRONMENT=development
DEBUG=False
TESTING=False
```

**Reference:**
- `ENVIRONMENT`: development, staging, or production
- `DEBUG`: Enable debug features
- `TESTING`: Running in test mode

## Environment-Specific Configurations

### Development
```env
ENVIRONMENT=development
DEBUG=True
LOG_LEVEL=DEBUG
WEB_API_DEBUG=True
```

### Production
```env
ENVIRONMENT=production
DEBUG=False
LOG_LEVEL=WARNING
WEB_API_DEBUG=False
OPC_SECURITY_POLICY=Basic256
```

### Docker
Set via docker-compose environment variables or `.env` file:
```yaml
services:
  opc-ua-server:
    environment:
      - ENVIRONMENT=container
      - OPC_SERVER_HOST=0.0.0.0
```

## Configuration Priority

1. **Environment Variables** (highest priority)
   ```bash
   OPC_SERVER_PORT=5000 python app.py
   ```

2. **.env File**
   ```bash
   # In .env
   OPC_SERVER_PORT=5000
   ```

3. **Defaults** (lowest priority)
   ```python
   # In config.py
   port: int = int(os.getenv("OPC_SERVER_PORT", 4840))
   ```

## Validation

Configuration is automatically validated on load:

```python
from config import config
config.validate()  # Raises AssertionError if invalid
```

Validation checks:
- Valid environment (development/staging/production)
- Retry count 0-100
- Collection interval 1-60 seconds
- Port 1-65535
- Timeout 1024ms-300s

## Dynamic Configuration

Change configuration at runtime:

```python
from config import config, server_config

# Original value
original_port = server_config.port

# Change in .env and reload (requires restart)
# config.server.port = 5000  # Don't do this - use .env instead

# Recommended: Use environment variables
os.environ['OPC_SERVER_PORT'] = '5000'
# Then restart the application
```

## Secrets Management

### Never commit `.env` to git

```bash
# In .gitignore
.env
.env.local
.env.*.local
```

### Use different credentials per environment

```env
# .env.development
API_KEY=dev-key-123

# .env.production (don't commit)
API_KEY=prod-key-abc123xyz
```

### Using environment variables in CI/CD

```bash
# GitHub Actions
- name: Set environment variables
  env:
    API_KEY: ${{ secrets.API_KEY }}
  run: python app.py
```

## Configuration Examples

### Local Development
```env
ENVIRONMENT=development
DEBUG=True
LOG_LEVEL=DEBUG
OPC_SERVER_HOST=localhost
HISTORIAN_DB_PATH=./data/historian.db
```

### Docker Compose
```env
ENVIRONMENT=container
DEBUG=False
OPC_SERVER_HOST=0.0.0.0
HISTORIAN_DB_PATH=/app/data/historian.db
LOG_FILE_PATH=/app/logs/simulation.log
```

### Remote Server
```env
ENVIRONMENT=production
OPC_SERVER_HOST=0.0.0.0
OPC_SERVER_PORT=4840
LOG_LEVEL=WARNING
HISTORIAN_RETENTION_DAYS=365
```

## Testing Configuration

```python
import os
os.environ['TESTING'] = 'True'
os.environ['ENVIRONMENT'] = 'development'

from config import config
assert config.testing == True
```

## Configuration Troubleshooting

### Configuration not loading

```bash
# Check if .env file exists
ls -la .env

# Verify variable is set
echo $OPC_SERVER_PORT

# Reload configuration module
python -c "from config import config; print(config.to_dict())"
```

### Type errors

Ensure environment variables are properly typed:

```python
# Wrong (string)
CLIENT_MAX_RETRIES="5"  # This is a string!

# Correct (coerced to int)
CLIENT_MAX_RETRIES=5    # config.py handles int conversion
```

### Validation failures

```bash
# Run with verbose output
python config.py

# Check logs for validation errors
grep "validation" logs/simulation.log
```

## Configuration Best Practices

1. **Use `.env.example`** as template
2. **Never commit `.env`** to version control
3. **Document all variables** in `.env.example`
4. **Use strong defaults** in config.py
5. **Validate on startup** in config.validate()
6. **Environment-specific files** for CI/CD
7. **Type hints** for all configuration values
8. **Logging for debugging** configuration issues

## Additional Resources

- [Python dotenv Documentation](https://github.com/theskumar/python-dotenv)
- [Pydantic Settings](https://docs.pydantic.dev/latest/concepts/settings/)
- [12-Factor App Configuration](https://12factor.net/config)
