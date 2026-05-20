# CNC OPC UA Component

This directory is reserved for a modular CNC (Computer Numerical Control) machine component implementation.

## Purpose

Future development of a standalone OPC UA CNC machine module with advanced machining capabilities, program management, and real-time monitoring.

## Planned Features

- Advanced G/M-code interpreter
- Multi-axis synchronization
- Tool library management
- Spindle and coolant control
- Program execution and monitoring
- Real-time position feedback
- Error/alarm handling
- Independent web control dashboard

## Current Status

Currently, CNC simulation is implemented in:
- `../client_cnc.py` - Monolithic CNC client simulator

## Integration Path

When this module is implemented:
1. Extract CNC logic from `client_cnc.py`
2. Implement advanced machining features
3. Create containerized CNC service
4. Deploy independently in Docker Compose
5. Add advanced control UI with toolpath visualization

## See Also

- `../client_cnc.py` - Current implementation
- `../web_app_cnc/` - CNC dashboard
- `../../docs/03_Machine_CNC.md` - CNC documentation
