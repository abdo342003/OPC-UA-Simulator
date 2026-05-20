# Modular Component Roadmap

This document outlines the planned modular expansion of the OPC UA Simulation System.

## Current Architecture (Monolithic)

All simulators are currently implemented as single client applications:

```
Serveur OPC UA ← ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─
                    ├── client_plc.py
                    ├── client_cnc.py
                    ├── client_controleur.py
                    ├── client_iiot.py
                    └── historian_opcua.py
```

## Future Modular Architecture

**Phase 1**: Extract components into separate modules  
**Phase 2**: Containerize each module  
**Phase 3**: Independent deployment and scaling  
**Phase 4**: Advanced features and AI/ML integration  

```
Serveur OPC UA ← ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─
    ├── PLC OPC UA/
    │   └── plc-simulator (Docker service)
    ├── CNC OPC UA/
    │   └── cnc-simulator (Docker service)
    ├── IIOT OPC UA/
    │   └── iiot-hub (Docker service)
    ├── Variateur OPC UA/
    │   └── motor-drive (Docker service)
    └── Controleur/
        └── controller (Docker service)
```

## Component Breakdown

### 1. PLC OPC UA Module
**Current**: `client_plc.py` (Monolithic)  
**Future**: Standalone modulable component  
**Priority**: High  
**Effort**: 1-2 weeks  

**Features to add:**
- Custom logic blocks/function blocks
- More digital I/O points
- Counters and timers
- Data logging
- Parameter persistence

### 2. CNC OPC UA Module
**Current**: `client_cnc.py` (Monolithic)  
**Future**: Standalone advanced machining controller  
**Priority**: High  
**Effort**: 3-4 weeks  

**Features to add:**
- Full G-code/M-code interpreter
- Toolpath visualization
- Multi-axis coordinated motion
- Collision detection
- Tool library management
- Program editor

### 3. IIoT OPC UA Module
**Current**: `client_iiot.py` (Monolithic)  
**Future**: Standalone sensor hub with analytics  
**Priority**: High  
**Effort**: 2-3 weeks  

**Features to add:**
- More sensor types
- Edge computing capabilities
- Machine learning for anomaly detection
- Time-series database integration
- Real-time dashboards
- Predictive maintenance

### 4. Variateur (VFD) OPC UA Module
**Current**: Not implemented  
**Future**: Standalone motor drive simulator  
**Priority**: Medium  
**Effort**: 2-3 weeks  

**Features:**
- AC motor simulation
- VFD control algorithms
- Energy efficiency monitoring
- Fault detection
- Parameter tuning interface

## Development Timeline

| Phase | Timeline | Components | Effort |
|-------|----------|------------|--------|
| **Phase 0** (Current) | Done | Monolithic clients | ✅ |
| **Phase 1** | Weeks 1-2 | Extract modules | 2 weeks |
| **Phase 2** | Weeks 3-4 | Containerize | 2 weeks |
| **Phase 3** | Weeks 5-8 | Advanced features | 4 weeks |
| **Phase 4** | Weeks 9-12 | ML/AI integration | 4 weeks |
| **Phase 5** | Ongoing | Production hardening | Continuous |

## Integration Points

### PLC ↔ CNC
- Signal control (spindle enable/disable)
- Tool change requests
- Machine status monitoring

### PLC ↔ Variateur
- Speed setpoint
- Enable/disable signals
- Overload detection

### IIoT ↔ All Components
- Temperature monitoring
- Vibration analysis
- Predictive maintenance signals
- Energy consumption tracking

### Controleur ↔ All Components
- Setpoint control
- Mode switching
- Parameter adjustment

## Technology Stack Options

### For Modularity
- **Microservices**: Independent containers, service discovery
- **Message Queue**: Kafka/RabbitMQ for async communication
- **API Gateway**: For unified access

### For Advanced Features
- **Machine Learning**: TensorFlow, PyTorch for anomaly detection
- **Time-Series DB**: InfluxDB, Prometheus for metrics
- **Visualization**: Grafana, Plotly for dashboards
- **Edge Computing**: TensorFlow Lite, ONNX for inference

## Risk Mitigation

### Backward Compatibility
- Maintain current client API
- Gradual migration path
- Feature flags for new capabilities

### Testing
- Unit tests for each module
- Integration tests across components
- Load testing for scalability

### Documentation
- Architecture decision records (ADRs)
- API documentation
- Deployment guides
- Troubleshooting guides

## Success Criteria

✅ Each component deployable independently  
✅ Horizontal scaling (multiple instances)  
✅ Advanced features working reliably  
✅ Performance optimized  
✅ Comprehensive test coverage  
✅ Production-ready documentation  

## Contributing

To implement a modular component:

1. **Design**: Create architecture document
2. **Extract**: Isolate logic from monolithic client
3. **Test**: Comprehensive test suite
4. **Document**: API and deployment docs
5. **Deploy**: Docker image and compose service
6. **Monitor**: Metrics and logging integration

## References

- [Microservices Architecture](https://microservices.io/)
- [12-Factor App](https://12factor.net/)
- [OPC UA Best Practices](https://opcfoundation.org/)

---

**Status**: Roadmap (Phase 1 ready to start)  
**Last Updated**: April 3, 2026  
**Next Review**: Quarterly
