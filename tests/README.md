# OPC UA Simulation - Test Suite

Comprehensive test coverage for the OPC UA simulation system.

## Running Tests

### Run all tests
```bash
pytest
pytest -v              # With detailed output
pytest -v --tb=long   # With full tracebacks
```

### Run specific test file
```bash
pytest tests/test_resilient_client.py
pytest tests/test_integration.py
```

### Run with coverage report
```bash
pytest --cov=./Controleur\ OPC\ UA --cov=./Serveur\ OPC\ UA --cov-report=html
# Coverage report will be in htmlcov/index.html
```

### Run only unit tests
```bash
pytest -m unit
```

### Run only integration tests
```bash
pytest -m integration
```

### Run tests in parallel (faster)
```bash
pip install pytest-xdist
pytest -n auto   # Uses all available CPU cores
```

## Test Structure

### Unit Tests
- `test_resilient_client.py` - Base client functionality
- `test_plc_simulator.py` - PLC logic and operations
- `test_controller_simulator.py` - PID controller calculations
- `test_cnc_simulator.py` - CNC machine operations
- `test_iiot_simulator.py` - IIoT sensor readings and alarms

### Integration Tests
- `test_integration.py` - Complete system interaction tests

## Test Coverage Goals

| Component | Target | Current |
|-----------|--------|---------|
| Resilient Client | 90% | — |
| PLC Simulator | 85% | — |
| Controller | 90% | — |
| CNC Simulator | 80% | — |
| IIoT Simulator | 85% | — |
| Overall | 85% | — |

## Continuous Integration

Tests run automatically on:
- Push to main/develop branches
- Pull requests
- Scheduled nightly runs

See `.github/workflows/tests.yml` for CI configuration.

## Writing New Tests

### Example async test:
```python
@pytest.mark.asyncio
async def test_my_async_function():
    result = await my_async_function()
    assert result == expected_value
```

### Example with mock:
```python
@pytest.mark.asyncio
async def test_with_mock(mocker):
    mock_client = mocker.AsyncMock()
    mock_client.connect.return_value = True
    
    result = await my_function(mock_client)
    mock_client.connect.assert_called_once()
```

### Example integration test:
```python
@pytest.mark.integration
@pytest.mark.asyncio
async def test_system_integration():
    # Setup
    server = await start_server()
    client = await connect_client()
    
    # Test
    result = await client.read_value()
    
    # Verify
    assert result is not None
    
    # Cleanup
    await client.disconnect()
    await server.stop()
```

## Troubleshooting

### Tests timeout
- Increase timeout: `pytest --timeout=300`
- Check if server is running for integration tests

### Import errors
- Ensure dependencies installed: `pip install -r requirements.txt`
- Check Python path includes project root

### Async test failures
- Verify pytest-asyncio is installed
- Check asyncio_mode in pytest.ini is set to 'auto'

## Performance Benchmarks

Run performance tests:
```bash
pytest tests/ -m perf --durations=10
```

This shows the 10 slowest tests and helps identify bottlenecks.

## Code Quality Checks

Before committing:
```bash
# Format code
black .

# Check code style
flake8 .

# Sort imports
isort .

# Type checking
mypy Controleur\ OPC\ UA/ Serveur\ OPC\ UA/

# All checks together
make quality  # if Makefile exists
```
