#!/usr/bin/env python3
"""Test script to detect and monitor Thrustmaster joystick input."""

from evdev import InputDevice, categorize, ecodes, list_devices
import sys


def main():
    """Find and monitor Thrustmaster joystick."""
    print("Searching for input devices...")
    devices = [InputDevice(path) for path in list_devices()]

    print("\nAvailable input devices:")
    for i, device in enumerate(devices):
        print(f"{i}: {device.name} at {device.path}")

    # Find Thrustmaster device
    thrustmaster = None
    for device in devices:
        if "thrustmaster" in device.name.lower():
            thrustmaster = device
            break

    if not thrustmaster:
        print("\nNo Thrustmaster device found!")
        print("Make sure your flight stick is connected.")
        return 1

    print(f"\nFound Thrustmaster device: {thrustmaster.name}")
    print(f"Path: {thrustmaster.path}")
    print("\nDevice capabilities:")
    print(thrustmaster.capabilities(verbose=True))

    print("\nMonitoring joystick input (press Ctrl+C to stop)...")
    print("Move the joystick to see axis values\n")

    try:
        for event in thrustmaster.read_loop():
            if event.type == ecodes.EV_ABS:
                # Get axis name
                axis_name = ecodes.ABS[event.code] if event.code in ecodes.ABS else f"Unknown({event.code})"

                # Get axis info for normalization
                abs_info = thrustmaster.absinfo(event.code)

                # Normalize to -1.0 to 1.0
                device_range = abs_info.max - abs_info.min
                normalized = ((event.value - abs_info.min) / device_range) * 2.0 - 1.0

                # Convert to gamepad range
                gamepad_value = int(normalized * 32767)

                print(f"{axis_name:12s}: raw={event.value:6d}  normalized={normalized:7.3f}  gamepad={gamepad_value:6d}")

            elif event.type == ecodes.EV_KEY:
                button_name = ecodes.BTN[event.code] if event.code in ecodes.BTN else f"Unknown({event.code})"
                action = "PRESSED" if event.value else "RELEASED"
                print(f"Button {button_name}: {action}")

    except KeyboardInterrupt:
        print("\n\nStopped monitoring.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
