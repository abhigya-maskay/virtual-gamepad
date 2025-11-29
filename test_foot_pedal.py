#!/usr/bin/env python3
"""Test script to identify Philips foot pedal button mappings."""

import evdev
from evdev import InputDevice, categorize, ecodes

def find_philips_pedal():
    """Find the Philips foot pedal device."""
    devices = [evdev.InputDevice(path) for path in evdev.list_devices()]

    for device in devices:
        if "philips" in device.name.lower() or "foot" in device.name.lower():
            return device

    return None

def main():
    # Find the foot pedal
    device = find_philips_pedal()

    if not device:
        print("Error: Could not find Philips foot pedal device")
        print("\nAvailable devices:")
        devices = [evdev.InputDevice(path) for path in evdev.list_devices()]
        for dev in devices:
            print(f"  {dev.path}: {dev.name}")
        return

    print(f"Found device: {device.name}")
    print(f"Device path: {device.path}")
    print("\nPress each foot pedal button to see its mapping...")
    print("(Press Ctrl+C to exit)\n")

    button_presses = {}

    try:
        for event in device.read_loop():
            if event.type == ecodes.EV_KEY:
                key_event = categorize(event)
                button_name = ecodes.BTN[event.code] if event.code in ecodes.BTN else f"BTN_{event.code}"

                if event.value == 1:  # Button press (not release)
                    if event.code not in button_presses:
                        button_presses[event.code] = button_name
                        print(f"Button pressed: {button_name} (code: {event.code})")
                        print(f"  - Event type: {event.type}")
                        print(f"  - Event code: {event.code}")
                        print(f"  - Event value: {event.value}")

                        # Show current mapping
                        print(f"\nButtons detected so far:")
                        for idx, (code, name) in enumerate(sorted(button_presses.items()), 1):
                            print(f"  Pedal button {idx}: {name} (code {code})")
                        print()

    except KeyboardInterrupt:
        print("\n\nTest completed!")
        print(f"\nSummary - Found {len(button_presses)} buttons:")
        for idx, (code, name) in enumerate(sorted(button_presses.items()), 1):
            print(f"  Pedal button {idx}: {name} (code {code})")

if __name__ == "__main__":
    main()
