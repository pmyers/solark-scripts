# CLAUDE.md - Development Guidelines

This file contains development guidelines, commands, and project-specific information for Claude Code to assist with this SolArk scripts repository.

## Project Overview

This repository contains Python scripts for debugging and monitoring SolArk 15k inverters via Modbus RTU communication. The scripts provide real-time fault detection, grid status monitoring, and flexible register monitoring capabilities.

## Development Commands

### Testing & Quality Assurance
```bash
# Run all scripts with --help to verify argument parsing
python3 fault_logger.py --help
python3 modbus_logger.py --help
python3 solark-monitor.py --help

# Test syntax and imports
python3 -m py_compile fault_logger.py
python3 -m py_compile modbus_logger.py
python3 -m py_compile solark-monitor.py

# Run with simulated/test parameters (will fail connection but test argument parsing)
python3 fault_logger.py --port /dev/null --logfile test.log --interval 1 --slave 1
```

### Code Style & Linting
```bash
# Install development dependencies if needed
pip install flake8 black pylint

# Code formatting (if black is preferred)
black *.py

# Linting
flake8 *.py --max-line-length=120
pylint *.py
```

### Git Operations
```bash
# Standard workflow
git add .
git commit -m "descriptive commit message"
git push origin main

# Check repository status
git status
git log --oneline -10
```

## Code Conventions

### Python Style Guidelines
- **Line Length**: Prefer 120 characters maximum
- **Imports**: Standard library first, then third-party (pymodbus), then local
- **Error Handling**: Graceful handling of Modbus communication errors
- **Logging**: ISO timestamp format for all log entries
- **Documentation**: Docstrings for all functions, inline comments for complex logic

### Modbus-Specific Conventions
- **Timeouts**: Use 2-second timeout for Modbus connections
- **Conflict Handling**: Always check for "multiple access on port" errors
- **Register Naming**: Use descriptive constants for register addresses
- **Fault Decoding**: Maintain fault maps based on official SolArk documentation

### File Structure
```
solark-scripts/
├── README.md              # User documentation
├── CLAUDE.md              # Development guidelines (this file)
├── fault_logger.py        # Fault monitoring script
├── modbus_logger.py       # Generic register monitoring
├── solark-monitor.py      # Unified monitoring script
└── docs/                  # Optional: Additional documentation
```

## Script Architecture

### Common Patterns
All scripts follow these patterns:

1. **Argument Parsing**: Use argparse with descriptive help text
2. **Modbus Client**: Standard configuration (9600 baud, N81, 2s timeout)
3. **Polling Loop**: Graceful handling of connection failures and errors
4. **Logging Strategy**: Console output for activity, file logging for events
5. **Error Categories**:
   - Connection failures (silent retry)
   - Polling conflicts (logged but not critical)
   - Unexpected errors (logged and displayed)

### Key Components

#### Modbus Configuration (Standard)
```python
client = ModbusSerialClient(
    port=args.port,
    baudrate=9600,
    parity='N',
    stopbits=1,
    bytesize=8,
    timeout=2
)
```

#### Error Handling Pattern
```python
if not response.isError():
    # Process successful response
    pass
else:
    error_string = str(response)
    if "multiple access on port" in error_string or "No response received" in error_string:
        # Known polling conflict - log quietly
        print(f"{timestamp} - Polling conflict detected. Skipping.")
    else:
        # Unexpected error - log prominently
        print(f"{timestamp} - UNEXPECTED MODBUS ERROR: {response}")
```

## SolArk-Specific Information

### Important Registers
- **103-106**: Fault registers (4 registers, 64 bits total)
- **194**: Grid relay status (0 = disconnected, 1+ = connected)
- **182**: Battery voltage (example register, varies by model)

### Fault Code Mapping
The fault codes are mapped based on official SolArk documentation:
- F08-F15: Register 103 (bits 8-15)
- F16-F29: Register 104 (bits 16-31)  
- F33-F47: Register 105 (bits 32-47)
- F48-F64: Register 106 (bits 48-63)

### Known Issues & Workarounds
1. **Polling Conflicts**: Multiple Modbus clients can cause occasional conflicts
   - Solution: Graceful error handling and retry logic
2. **Register Bit Mapping**: Some documentation discrepancies exist
   - Solution: Test with real hardware and document observed behavior
3. **Grid Status Detection**: Register 194 behavior confirmed through testing
   - 0 = Grid disconnected (relay open)
   - Non-zero = Grid connected

## Development Guidelines

### Adding New Scripts
1. Follow the established argument parsing pattern
2. Include comprehensive help text and examples
3. Implement the standard error handling patterns
4. Add documentation to README.md
5. Test with real hardware when possible

### Modifying Existing Scripts
1. Maintain backward compatibility for command-line arguments
2. Test all error handling paths
3. Update documentation if behavior changes
4. Consider impact on other scripts sharing the Modbus connection

### Testing Strategy
1. **Syntax Testing**: Use py_compile to verify syntax
2. **Argument Testing**: Run with --help and invalid arguments
3. **Connection Testing**: Test with invalid ports to verify error handling
4. **Hardware Testing**: Test with actual SolArk hardware when available
5. **Conflict Testing**: Run multiple scripts simultaneously to test conflict handling

## Security Considerations

### Safe Practices
- **Read-Only Operations**: All scripts only read from Modbus registers
- **No Credential Storage**: No sensitive information stored in scripts
- **Local Access Only**: Scripts designed for local serial connection
- **Input Validation**: All user inputs validated and sanitized

### Potential Risks
- **Serial Port Access**: Requires appropriate permissions
- **Log File Location**: Ensure log files are written to safe locations
- **Error Messages**: Avoid logging sensitive system information

## Dependencies

### Required
- `pymodbus`: Modbus communication library
- `argparse`: Command-line argument parsing (built-in)
- `time`: Sleep and timing functions (built-in)
- `datetime`: Timestamp generation (built-in)

### Development (Optional)
- `black`: Code formatting
- `flake8`: Linting and style checking
- `pylint`: Additional code analysis

## Deployment Notes

### Target Environment
- **OS**: Linux (primary), potentially Windows/macOS
- **Python**: 3.6+ required
- **Hardware**: USB-to-RS485 adapter required
- **Permissions**: Serial port access required

### Installation Process
1. Clone repository
2. Install pymodbus (`pip install pymodbus`)
3. Configure serial port permissions
4. Test with hardware connection

## Future Enhancements

### Potential Features
1. **Web Dashboard**: Real-time monitoring web interface
2. **Alert System**: Email/SMS notifications for critical faults
3. **Data Export**: CSV export for analysis
4. **Multiple Inverters**: Support for monitoring multiple units
5. **Configuration Files**: YAML/JSON configuration instead of command-line args

### Code Improvements
1. **Async Operations**: Consider asyncio for multiple concurrent monitors
2. **Database Integration**: Store historical data in SQLite/PostgreSQL
3. **Unit Tests**: Comprehensive test suite with mocked Modbus responses
4. **Type Hints**: Add Python type annotations for better IDE support

## Troubleshooting

### Common Development Issues
1. **Import Errors**: Ensure pymodbus is installed (`pip install pymodbus`)
2. **Permission Errors**: Add user to dialout group or use sudo
3. **Port Not Found**: Check available ports with `ls /dev/ttyUSB*`
4. **Timeout Issues**: Increase timeout or check hardware connections

### Debug Techniques
1. **Verbose Logging**: Add debug prints to track script execution
2. **Hardware Testing**: Use modbus testing tools to verify communication
3. **Error Isolation**: Test individual components (connection, reading, parsing)
4. **Documentation Review**: Cross-reference with official SolArk Modbus docs

## Resources

### Documentation
- SolArk Modbus documentation (referenced in scripts)
- PyModbus documentation: https://pymodbus.readthedocs.io/
- Modbus RTU specification

### Tools
- Modbus testing tools (mbpoll, modbus-cli)
- Serial port monitoring (minicom, screen)
- Logic analyzers for RS485 troubleshooting