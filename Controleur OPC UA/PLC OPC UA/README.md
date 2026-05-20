# PLC OPC UA Component

This directory is reserved for a modular PLC (Programmable Logic Controller) component implementation.

## Purpose

Future development of a standalone OPC UA PLC module that can be independently configured, deployed, and monitored.

## Planned Features

- Standalone PLC node configuration
- Custom logic blocks
- I/O mapping
- Parameter persistence
- Independent web dashboard

## Current Status

Currently, PLC simulation is implemented in:
- `../client_plc.py` - Monolithic PLC client simulator

## Integration Path

When this module is implemented:
1. Extract PLC logic from `client_plc.py`
2. Create containerized PLC service
3. Deploy independently in Docker Compose
4. Add custom configuration UI

## See Also

- `../client_plc.py` - Current implementation
- `../web_app_plc_iiot/` - PLC dashboard
- `../../docs/04_PLC_IIoT.md` - PLC documentation
