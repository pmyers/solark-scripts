#!/usr/bin/env python3

import argparse
import time
from datetime import datetime
from pymodbus.client import ModbusSerialClient

# This fault map is built from the "Modbus Sol-Ark READ ONLY XX26+.pdf" and "Modbus Sol-Ark V1.3(Public Release).pdf"
# It maps the bit number (0-63) to a fault code and description.
FAULT_MAP = {
    # Register 103 (Bits 0-15)
    8: ("F08", "GFDI_Relay_Failure"),
    13: ("F13", "Grid_Mode_changed (Notification)"),
    14: ("F14", "DC_OverCurr_Fault"),
    15: ("F15", "SW_AC_OverCurr_Fault"),
    # Register 104 (Bits 16-31)
    16: ("F16", "GFCI_Failure"),
    18: ("F18", "HW_Ac_OverCurr_Fault"),
    20: ("F20", "Tz_Dc_OverCurr_Fault"),
    22: ("F22", "Tz_EmergStop_Fault"),
    23: ("F23", "Tz_GFCI_OC_Fault"),
    24: ("F24", "DC_Insulation_ISO_Fault"),
    26: ("F26", "BusUnbalance_Fault"),
    29: ("F29", "Parallel_CANBus_Fault"),
    # Register 105 (Bits 32-47)
    33: ("F33", "AC_OverCurr_Fault"),
    34: ("F34", "AC_Overload_Fault"),
    35: ("F35", "AC_NoUtility_Fault"),
    37: ("F37", "DCLLC_Soft_Over_Cur"),
    39: ("F39", "DCLLC_Over_Current"),
    40: ("F40", "Batt_Over_Current"),
    41: ("F41", "Parallel_System_Stop_Fault"),
    45: ("F45", "AC_UV_OverVolt_Fault"),
    46: ("F46", "Parallel_Aux_Fault"),
    47: ("F47", "AC_OverFreq_Fault"),
    # Register 106 (Bits 48-63)
    48: ("F48", "AC_UnderFreq_Fault"),
    55: ("F55", "DC_VoltHigh_Fault"),
    56: ("F56", "DC_VoltLow_Fault"),
    58: ("F58", "BMS_Communication_Fault"),
    61: ("F61", "Button_Manual_OFF"),
    63: ("F63", "Arc_Fault"),
    64: ("F64", "Heatsink_HighTemp_Fault"), # Note: Bit 64 does not exist, likely a typo in doc for Bit 62 or 63. Assuming 63 based on context.
}

def decode_faults(registers):
    """Decodes a list of 4 registers into a list of active fault strings."""
    if len(registers) != 4:
        return []

    combined_fault_bits = (registers[3] << 48) | (registers[2] << 32) | (registers[1] << 16) | registers[0]

    if combined_fault_bits == 0:
        return []

    active_faults = []
    for bit_position in range(64):
        if (combined_fault_bits >> bit_position) & 1:
            fault = FAULT_MAP.get(bit_position + 1)
            if fault:
                active_faults.append(f"{fault[0]}: {fault[1]}")

    return active_faults

def main():
    """Main function to run the unified Modbus monitor."""
    parser = argparse.ArgumentParser(description="A unified Modbus RTU monitor for Sol-Ark inverters.")
    parser.add_argument('--port', required=True, help="The serial port device (e.g., /dev/ttyUSB1)")
    parser.add_argument('--logfile', required=True, help="Path to the output log file.")
    parser.add_argument('--interval', type=int, default=10, help="Polling interval in seconds (default: 10).")
    parser.add_argument('--slave', type=int, default=1, help="Modbus slave ID (default: 1).")

    args = parser.parse_args()

    # Define the start and end registers we care about
    START_REGISTER = 103 # First fault register
    RELAY_REGISTER = 194 # Grid Relay status
    READ_COUNT = (RELAY_REGISTER - START_REGISTER) + 1

    # Calculate local indices for our data within the response list
    FAULT_REGISTERS_SLICE = slice(0, 4)
    RELAY_REGISTER_INDEX = RELAY_REGISTER - START_REGISTER


    print("--- Sol-Ark Unified Monitor Initialized ---")
    print(f"Polling Port:     {args.port}")
    print(f"Polling Interval: {args.interval} seconds")
    print(f"Logging Events to: {args.logfile}")
    print("-----------------------------------------")
    print("Starting polling loop... Press Ctrl+C to stop.")

    client = ModbusSerialClient(port=args.port, baudrate=9600, parity='N', stopbits=1, bytesize=8, timeout=2)

    try:
        while True:
            timestamp = datetime.now().isoformat()

            if not client.connect():
                time.sleep(args.interval)
                continue

            try:
                response = client.read_holding_registers(address=START_REGISTER, count=READ_COUNT, slave=args.slave)

                if not response.isError():
                    print(f"{timestamp} - Poll successful.")

                    # 1. Check for active faults
                    fault_registers = response.registers[FAULT_REGISTERS_SLICE]
                    active_faults = decode_faults(fault_registers)
                    if active_faults:
                        # Format the raw register values for logging
                        raw_values_str = f"Raw Registers [103-106]: {fault_registers[0]}, {fault_registers[1]}, {fault_registers[2]}, {fault_registers[3]}"
                        log_message = f"{timestamp} - ACTIVE FAULTS: {', '.join(active_faults)} ({raw_values_str})"
                        print(log_message)
                        with open(args.logfile, 'a') as f:
                            f.write(log_message + '\n')

                    # 2. Check grid relay status based on user's real-world testing
                    relay_status = response.registers[RELAY_REGISTER_INDEX]
                    if relay_status == 0: # 0 means disconnected based on user testing
                        log_message = f"{timestamp} - GRID STATUS: Disconnected (Relay Open, Value: 0)"
                        print(log_message)
                        with open(args.logfile, 'a') as f:
                            f.write(log_message + '\n')

                else:
                    error_string = str(response)
                    if "multiple access on port" in error_string or "No response received" in error_string:
                        print(f"{timestamp} - Polling conflict detected. Skipping.")
                    else:
                        print(f"{timestamp} - UNEXPECTED MODBUS ERROR: {response}")

            except Exception as e:
                print(f"{timestamp} - SCRIPT ERROR: {e}")

            finally:
                client.close()

            time.sleep(args.interval)

    except KeyboardInterrupt:
        print("\nPolling stopped by user.")
    finally:
        if client.is_open:
            client.close()
        print("Script finished.")

if __name__ == "__main__":
    main()
