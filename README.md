# SolArk 15k Inverter Debug Scripts

A collection of Python scripts for monitoring, debugging, and troubleshooting SolArk 15k inverter systems via Modbus RTU communication.

## Overview

These scripts provide real-time monitoring and logging capabilities for SolArk 15k inverters, helping diagnose issues like fault conditions, grid disconnections, and register value monitoring.

## Features

- **Fault Detection & Logging**: Comprehensive fault code decoding based on official SolArk Modbus documentation
- **Grid Status Monitoring**: Real-time grid relay status tracking
- **Flexible Register Monitoring**: Monitor any Modbus register with custom trigger rules
- **Conflict-Aware Polling**: Handles multiple script polling conflicts gracefully
- **Timestamped Logging**: All events logged with ISO timestamps for analysis

## Requirements

- Python 3.6+
- `pymodbus` library
- Serial connection to SolArk inverter (typically USB-to-RS485 adapter)
- SolArk 15k inverter with Modbus RTU enabled

## Installation

1. Clone this repository:
```bash
git clone https://github.com/pmyers/solark-scripts.git
cd solark-scripts
```

2. Install required dependencies:
```bash
pip install pymodbus
```

## Scripts

### 1. `fault_logger.py`
Monitors and logs SolArk fault codes from registers 103-106.

**Features:**
- Decodes 30+ fault codes (F08-F64) based on official documentation
- Logs only when faults are active
- Handles polling conflicts with other Modbus clients

**Usage:**
```bash
./fault_logger.py --port /dev/ttyUSB0 --logfile faults.log --interval 10 --slave 1
```

**Parameters:**
- `--port`: Serial port device (e.g., `/dev/ttyUSB0`, `/dev/ttyUSB1`)
- `--logfile`: Output log file path
- `--interval`: Polling interval in seconds (default: 10)
- `--slave`: Modbus slave ID (default: 1)

**Example Output:**
```
2024-01-15T10:30:00.123456 - ACTIVE FAULTS DETECTED: F35: AC_NoUtility_Fault, F45: AC_UV_OverVolt_Fault
```

### 2. `modbus_logger.py`
Generic Modbus register monitor with conditional logging based on custom rules.

**Features:**
- Monitor any single Modbus register
- Flexible trigger rules (==, !=, <, >, <=, >=)
- Logs only when conditions are met
- Console output for all polls to show activity

**Usage:**
```bash
./modbus_logger.py --port /dev/ttyUSB0 --register 194 --rule "==:0" --logfile grid_events.log --interval 15
```

**Parameters:**
- `--port`: Serial port device
- `--register`: Modbus register number to monitor
- `--rule`: Trigger rule in format `operator:value` (e.g., `==:0`, `>:5000`, `!=:1`)
- `--logfile`: Output log file path
- `--interval`: Polling interval in seconds (default: 15)
- `--slave`: Modbus slave ID (default: 1)

**Example Rules:**
- `==:0` - Log when register equals 0
- `>:5000` - Log when register is greater than 5000
- `!=:1` - Log when register is not equal to 1

### 3. `solark-monitor.py`
Unified monitoring script that combines fault detection and grid status monitoring.

**Features:**
- Monitors fault registers (103-106) and grid relay status (194)
- Logs both fault conditions and grid disconnection events
- Single script for comprehensive system monitoring
- Efficient bulk register reading

**Usage:**
```bash
./solark-monitor.py --port /dev/ttyUSB0 --logfile system_events.log --interval 10 --slave 1
```

**Parameters:**
- `--port`: Serial port device
- `--logfile`: Output log file path
- `--interval`: Polling interval in seconds (default: 10)
- `--slave`: Modbus slave ID (default: 1)

**Example Output:**
```
2024-01-15T10:30:00.123456 - ACTIVE FAULTS: F35: AC_NoUtility_Fault (Raw Registers [103-106]: 0, 0, 8, 0)
2024-01-15T10:30:00.123456 - GRID STATUS: Disconnected (Relay Open, Value: 0)
```

## Fault Codes Reference

The scripts decode the following fault codes based on SolArk Modbus documentation:

| Code | Description | Register | Bit |
|------|-------------|----------|-----|
| F08 | GFDI Relay Failure | 103 | 8 |
| F13 | Grid Mode Changed (Notification) | 103 | 13 |
| F14 | DC Over Current Fault | 103 | 14 |
| F15 | SW AC Over Current Fault | 103 | 15 |
| F16 | GFCI Failure | 104 | 16 |
| F18 | HW AC Over Current Fault | 104 | 18 |
| F35 | AC No Utility Fault | 105 | 35 |
| F45 | AC UV/Over Volt Fault | 105 | 45 |
| F58 | BMS Communication Fault | 106 | 58 |
| F63 | Arc Fault | 106 | 63 |

*See script source code for complete fault mapping (30+ codes)*

## Common Use Cases

### Monitor for Grid Outages
```bash
# Monitor grid relay status - logs when grid disconnects (value = 0)
./modbus_logger.py --port /dev/ttyUSB0 --register 194 --rule "==:0" --logfile grid_outages.log --interval 5
```

### Continuous Fault Monitoring
```bash
# Monitor all fault conditions continuously
./fault_logger.py --port /dev/ttyUSB0 --logfile continuous_faults.log --interval 30
```

### Battery Voltage Monitoring
```bash
# Monitor battery voltage (register varies by model) - alert when low
./modbus_logger.py --port /dev/ttyUSB0 --register 182 --rule "<:4800" --logfile low_battery.log --interval 60
```

### Comprehensive System Monitoring
```bash
# Monitor both faults and grid status in one script
./solark-monitor.py --port /dev/ttyUSB0 --logfile system_monitor.log --interval 15
```

## Troubleshooting

### Common Issues

**Permission Denied on Serial Port:**
```bash
sudo chmod 666 /dev/ttyUSB0
# or add user to dialout group:
sudo usermod -a -G dialout $USER
```

**Multiple Access Errors:**
- The scripts handle polling conflicts gracefully
- Consider increasing `--interval` if multiple scripts are running
- SolArk inverters can handle multiple Modbus clients but may occasionally conflict

**No Response from Inverter:**
- Verify correct serial port (`ls /dev/ttyUSB*`)
- Check Modbus settings on inverter (typically 9600 baud, slave ID 1)
- Ensure proper RS485 wiring and termination

### Serial Port Detection
```bash
# List available serial ports
ls /dev/ttyUSB*

# Monitor system logs for USB device connections
dmesg | grep tty
```

## Hardware Requirements

- **RS485 to USB Adapter**: Required for connecting to SolArk Modbus port
- **Modbus Cable**: Connect adapter to SolArk's Modbus terminals (A+, B-, GND)
- **SolArk 15k Inverter**: With Modbus RTU enabled (default on most units)

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-script`)
3. Commit your changes (`git commit -am 'Add new monitoring script'`)
4. Push to the branch (`git push origin feature/new-script`)
5. Create a Pull Request

## Documentation References

These scripts are based on the following SolArk documentation:
- "Modbus Sol-Ark READ ONLY XX26+.pdf"
- "Modbus Sol-Ark V1.3(Public Release).pdf"

## License

This project is open source. Please refer to the LICENSE file for details.

## Disclaimer

These scripts are provided as-is for debugging and monitoring purposes. Use at your own risk. Always consult official SolArk documentation and support for critical system issues.