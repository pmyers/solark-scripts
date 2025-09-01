#!/usr/bin/env python3

import argparse
import time
from datetime import datetime
from pymodbus.client import ModbusSerialClient

def parse_rule(rule_str):
    """Parses a rule string like '==:1' into an operator and a value."""
    try:
        operator, value_str = rule_str.split(':', 1)
        value = int(value_str)
        supported_operators = ['==', '!=', '<', '>', '<=', '>=']
        if operator not in supported_operators:
            raise ValueError(f"Unsupported operator: {operator}")
        return operator, value
    except Exception as e:
        print(f"Error: Invalid rule format '{rule_str}'. Please use format like '==:1' or '<:5000'.")
        raise e

def evaluate_rule(operator, rule_value, actual_value):
    """Evaluates if the actual value matches the rule."""
    if operator == '==':
        return actual_value == rule_value
    if operator == '!=':
        return actual_value != rule_value
    if operator == '<':
        return actual_value < rule_value
    if operator == '>':
        return actual_value > rule_value
    if operator == '<=':
        return actual_value <= rule_value
    if operator == '>=':
        return actual_value >= rule_value
    return False

def main():
    """Main function to run the Modbus poller and logger."""
    parser = argparse.ArgumentParser(
        description="A Modbus RTU poller that logs when a specific rule is met.",
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument('--port', required=True, help="The serial port device (e.g., /dev/ttyUSB1)")
    parser.add_argument('--register', required=True, type=int, help="The Modbus register to read.")
    parser.add_argument('--rule', required=True, help="The rule to trigger logging (e.g., '==:1', '!=:2', '<:5000').")
    parser.add_argument('--logfile', required=True, help="Path to the output log file.")
    parser.add_argument('--interval', type=int, default=15, help="Polling interval in seconds (default: 10).")
    parser.add_argument('--slave', type=int, default=1, help="Modbus slave ID (default: 1).")

    args = parser.parse_args()

    try:
        rule_operator, rule_value = parse_rule(args.rule)
    except ValueError:
        return # Exit if the rule is invalid

    print("--- Modbus Logger Initialized ---")
    print(f"Polling Port:     {args.port}")
    print(f"Polling Register: {args.register}")
    print(f"Polling Interval: {args.interval} seconds")
    print(f"Logging to File:  {args.logfile}")
    print(f"Log Trigger Rule: Value {rule_operator} {rule_value}")
    print("---------------------------------")
    print("Starting polling loop... Press Ctrl+C to stop.")

    client = ModbusSerialClient(
        port=args.port,
        baudrate=9600,
        parity='N',
        stopbits=1,
        bytesize=8,
        timeout=2
    )

    try:
        while True:
            timestamp = datetime.now().isoformat()

            if not client.connect():
                # Silently ignore connection failures, which are likely due to contention.
                time.sleep(args.interval)
                continue # Skip to the next loop iteration

            try:
                # Read one holding register (function code 0x03)
                response = client.read_holding_registers(address=args.register, count=1, slave=args.slave)

                if not response.isError():
                    actual_value = response.registers[0]
                    # Print every successful poll to the console to show the script is alive
                    print(f"{timestamp} - Polled register {args.register}, got value: {actual_value}")

                    # Check if the value matches the rule to log it
                    if evaluate_rule(rule_operator, rule_value, actual_value):
                        log_message = f"{timestamp} - RULE MATCH: Register {args.register} value is {actual_value}, matching rule ({args.rule})."
                        # Print the match to console for immediate feedback
                        print(log_message)
                        # Write ONLY the rule match to the log file
                        with open(args.logfile, 'a') as f:
                            f.write(log_message + '\n')
                else:
                    # Check for the specific contention error message and silently ignore it
                    error_string = str(response)
                    if "multiple access on port" in error_string or "No response received" in error_string:
                        # This is a known contention error, print a quiet message to console and continue.
                        print(f"{timestamp} - Polling conflict detected. Skipping.")
                    else:
                        # This is a different, unexpected Modbus error. Print to console but DO NOT log to the file.
                        print(f"{timestamp} - UNEXPECTED MODBUS ERROR: {response}")

            except Exception as e:
                # Print other script errors to console but DO NOT log to the file.
                print(f"{timestamp} - SCRIPT ERROR: {e}")

            finally:
                client.close()

            # Wait for the next interval
            time.sleep(args.interval)

    except KeyboardInterrupt:
        print("\nPolling stopped by user.")
    finally:
        if client.is_open:
            client.close()
        print("Script finished.")

if __name__ == "__main__":
    main()
