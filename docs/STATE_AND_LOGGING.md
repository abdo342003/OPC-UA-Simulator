# State Persistence & Logging Guide

## Overview

The OPC UA Simulation System includes comprehensive state persistence and structured logging capabilities to ensure data integrity and provide visibility into system operations.

## State Persistence

### Purpose

State persistence allows the simulation system to:
- **Survive restarts**: Simulator state is saved on shutdown and restored on startup
- **Resume operations**: Continue from where it left off
- **Audit trail**: Track state changes over time
- **Debugging**: Replay state history for troubleshooting

### Features

#### Supported Components
- **PLC Simulator**: Digital inputs, outputs, cycle count, status
- **Controller**: Mode, setpoint, process value, PID state
- **CNC Machine**: Position, spindle speed, tool, program, state
- **IIoT Sensors**: Temperature, humidity, pressure, vibration, energy

#### Storage Options
- **JSON Format** (default): Human-readable, easy debugging
- **Pickle Format**: Faster serialization, more compact
- **Automatic Rotation**: Keep state files manageable

### Usage

#### In Python Code

```python
from state_persistence import (
    StatePersistence, 
    PLCState, 
    ControllerState,
    CNCState,
    IIoTState,
    save_simulator_state_on_shutdown,
    restore_simulator_state_on_startup
)

# Initialize persistence
persistence = StatePersistence(state_dir="./state", use_json=True)

# Create a state
plc_state = PLCState(
    data={
        "input_1": True,
        "input_2": False,
        "output_1": False,
        "cycle_count": 123,
    }
)

# Save state
persistence.save_state(plc_state)

# Load state
loaded_state = persistence.load_state("PLC", PLCState)
print(loaded_state.data)

# Save all states
all_states = {
    "plc": plc_state,
    "controller": controller_state,
}
persistence.save_all_states(all_states)

# Load all states
states = persistence.load_all_states()

# Clear states
persistence.clear_all_states()
```

#### With Client Simulators

```python
import asyncio
from state_persistence import restore_simulator_state_on_startup, save_simulator_state_on_shutdown

async def main():
    # Restore previous state on startup
    states = await restore_simulator_state_on_startup()
    
    # Use restored state if available
    if "PLC" in states:
        initial_state = states["PLC"].data
    
    # ... run simulation ...
    
    # Save state on shutdown
    await save_simulator_state_on_shutdown(current_states)

if __name__ == "__main__":
    asyncio.run(main())
```

#### State File Structure

**JSON Format** (./state/plc_state.json):
```json
{
  "timestamp": "2024-04-03T15:30:45.123456",
  "version": "1.0",
  "component_name": "PLC",
  "data": {
    "input_1": true,
    "input_2": false,
    "output_1": false,
    "output_2": true,
    "cycle_count": 42,
    "status": "Running"
  }
}
```

### Configuration

#### Directory Structure
```
project/
├── state/                 # State files directory
│   ├── plc_state.json
│   ├── controller_state.json
│   ├── cnc_state.json
│   └── iiot_state.json
├── logs/                  # Log files directory
└── config.py
```

#### Environment Variables
```env
# State persistence
STATE_PERSISTENCE_ENABLED=True
STATE_DIR=./state
STATE_FORMAT=json  # or 'pickle'

# Automatic saves
AUTO_SAVE_INTERVAL=300  # seconds
AUTO_SAVE_ON_SHUTDOWN=True
```

## Logging

### Purpose

Structured logging provides:
- **Visibility**: Understand system behavior and issues
- **Debugging**: Detailed information about problems
- **Monitoring**: Track system health and performance
- **Audit Trail**: Record of all important events

### Logging Levels

| Level | Purpose | Example |
|-------|---------|---------|
| **DEBUG** | Detailed diagnostic info | Variable values, function calls |
| **INFO** | General informational messages | Component startup, state changes |
| **WARNING** | Warning messages | Connection timeout, high values |
| **ERROR** | Error messages | Connection failed, invalid values |
| **CRITICAL** | Critical failures | System shutdown required |

### Usage

#### Basic Logging

```python
import logging
from logging_setup import get_logger

# Get logger for your module
logger = get_logger("plc_simulator")

logger.debug("Detailed debug information")
logger.info("General info message")
logger.warning("Warning message")
logger.error("Error message")
logger.critical("Critical failure")
```

#### Logger Levels

```python
# Set logger level
logger.setLevel(logging.DEBUG)  # Show all messages
logger.setLevel(logging.WARNING)  # Only warnings and above
```

#### Logging with Context

```python
from logging_setup import LogContext

# Add context to logs
with LogContext(logger, component="PLC", cycle=42):
    logger.info("Processing data")  # Log includes component and cycle
```

#### Performance Logging

```python
from logging_setup import log_performance
import time

start = time.time()
# ... do something ...
duration = (time.time() - start) * 1000
log_performance(logger, "data_read", duration)
# Output: Performance: data_read completed in 123.45ms
```

#### Metrics Logging

```python
from logging_setup import log_metrics

metrics = {
    "messages_processed": 1000,
    "errors": 5,
    "duration_ms": 1234.56,
    "avg_latency_ms": 1.23,
}
log_metrics(logger, metrics)
```

### Configuration

#### Environment Variables

```env
# Logging
LOG_LEVEL=INFO
LOG_FORMAT=%(asctime)s - %(name)s - %(levelname)s - %(message)s
LOG_FILE_PATH=./logs/simulation.log
LOG_MAX_BYTES=10485760  # 10 MB
LOG_BACKUP_COUNT=5      # Keep 5 backup files
LOG_TO_FILE=True
LOG_TO_CONSOLE=True
```

#### Log File Configuration

```python
from logging_setup import setup_logging

# Setup custom logging
logger = setup_logging(
    name="my-app",
    level="INFO",
    log_file="./logs/app.log",
    json_output=True,        # Use JSON format
    console_output=True      # Also output to console
)
```

### Log Output Examples

#### Console Output
```
2024-04-03 15:30:45,123 - opc-ua-simulation.plc - INFO - PLC connecté au serveur: opc.tcp://localhost:4840/freeopcua/server/
2024-04-03 15:30:46,234 - opc-ua-simulation.plc - INFO - Namespace PLC trouvé: ns=2
2024-04-03 15:30:47,345 - opc-ua-simulation.plc - INFO - [Cycle 1] État PLC:
```

#### JSON Output (Structured Logging)
```json
{
  "message": "PLC connecté au serveur",
  "timestamp": "2024-04-03T15:30:45.123456",
  "level": "INFO",
  "module": "client_plc",
  "function": "connect",
  "line": 42,
  "component": "plc_simulator"
}
```

### Best Practices

#### What to Log

✓ **Do Log:**
- Component startup/shutdown
- Connection events (success/failure)
- State changes
- Errors and exceptions
- Performance metrics
- Warnings about thresholds

✗ **Don't Log:**
- Sensitive data (passwords, keys)
- Large data structures
- Excessive debug output in production
- Personal/private information

#### Log Levels Guide

```python
# DEBUG: Help developers understand code execution
logger.debug(f"Processing value: {value}, normalized: {normalized}")

# INFO: Important state changes
logger.info(f"Component {name} started successfully")

# WARNING: Potentially problematic situations
logger.warning(f"Response time high: {response_time_ms}ms")

# ERROR: Something went wrong
logger.error(f"Failed to connect to OPC UA server: {error}")

# CRITICAL: System cannot continue
logger.critical("Database corrupted, shutting down")
```

#### Structured Data

```python
import json

# Good: Structured metrics
metrics = {
    "component": "historian",
    "event": "data_collected",
    "records": 1000,
    "duration_ms": 234,
}
logger.info(f"Metrics: {json.dumps(metrics)}")

# Not as good: Unstructured text
logger.info(f"collected {records} records in {duration} ms")
```

### Monitoring Log Files

#### View Real-time Logs
```bash
# Follow logs (like tail -f)
tail -f logs/simulation.log

# Last 100 lines
tail -n 100 logs/simulation.log

# Search for errors
grep ERROR logs/simulation.log

# Count by level
grep INFO logs/simulation.log | wc -l
grep ERROR logs/simulation.log | wc -l
```

#### Parse JSON Logs
```bash
# Using jq
cat logs/simulation.log | jq '.level, .message'

# Filter by level
cat logs/simulation.log | jq 'select(.level == "ERROR")'

# Extract metrics
cat logs/simulation.log | jq 'select(.event == "data_collected")'
```

#### Analyze Logs
```bash
# Count occurrences
grep -c "ERROR" logs/simulation.log

# Find slowest operations
grep "Performance:" logs/simulation.log | sort -t: -k2 -rn | head 10

# Timeline of events
grep "INFO" logs/simulation.log | cut -d' ' -f1-2 | uniq -c
```

## Integration Example

### Complete Application with State & Logging

```python
import asyncio
from logging_setup import get_logger
from state_persistence import restore_simulator_state_on_startup, save_simulator_state_on_shutdown
from Controleur_OPC_UA.client_plc import SimulateurPLC

logger = get_logger("application")

async def main():
    logger.info("Starting OPC UA Simulation System")
    
    try:
        # 1. Restore previous state
        logger.info("Restoring previous state...")
        states = await restore_simulator_state_on_startup()
        
        # 2. Initialize PLC with restored state
        plc = SimulateurPLC()
        if "PLC" in states:
            plc.nodes["cycle_count"] = states["PLC"].data.get("cycle_count", 0)
            logger.info(f"PLC restored with cycle count: {plc.cycle_count}")
        
        # 3. Connect to server
        logger.info("Connecting to OPC UA server...")
        if not await plc.connect_with_retry():
            logger.error("Failed to connect to server")
            return
        
        # 4. Run simulation
        logger.info("Starting simulation loop...")
        await plc.run_logic()
    
    except KeyboardInterrupt:
        logger.info("Shutdown requested by user")
    
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
    
    finally:
        # 5. Save state on shutdown
        logger.info("Saving state before shutdown...")
        await save_simulator_state_on_shutdown({
            "plc": plc_state
        })
        
        # 6. Cleanup
        await plc.disconnect()
        logger.info("✓ Shutdown complete")

if __name__ == "__main__":
    asyncio.run(main())
```

## References

- [Python Logging Documentation](https://docs.python.org/3/library/logging.html)
- [Python JSON Logger](https://pypi.org/project/python-json-logger/)
- [12-Factor App Logs](https://12factor.net/logs)
- [Structured Logging Best Practices](https://www.kartar.net/2015/12/structured-logging/)
