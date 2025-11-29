#!/usr/bin/env python3
"""Interactive tool to identify which physical pedal is which."""

import evdev
from evdev import InputDevice, ecodes

def find_philips_pedal():
    """Find the Philips foot pedal device."""
    devices = [evdev.InputDevice(path) for path in evdev.list_devices()]
    for device in devices:
        if "philips" in device.name.lower() or "foot" in device.name.lower():
            return device
    return None

def main():
    device = find_philips_pedal()

    if not device:
        print("Error: Could not find Philips foot pedal device")
        return

    print(f"Found: {device.name}")
    print("\n" + "="*60)
    print("PEDAL IDENTIFICATION TOOL")
    print("="*60)
    print("\nPress ONLY ONE pedal at a time and tell me its physical position.")
    print("(e.g., 'leftmost', 'second from left', 'third from left', 'rightmost')")
    print("\nPress Ctrl+C when done\n")

    button_map = {
        288: "pedal_1 (BTN_TRIGGER)",
        289: "pedal_2 (BTN_THUMB)",
        290: "pedal_3 (BTN_THUMB2)",
        291: "pedal_4 (BTN_TOP)"
    }

    current_mapping = {
        "pedal_1": "A button (Jump/Accept)",
        "pedal_2": "B button (Crouch/Cancel)",
        "pedal_3": "X button (Interact/Action)",
        "pedal_4": "Y button (Reload/Special)"
    }

    try:
        for event in device.read_loop():
            if event.type == ecodes.EV_KEY and event.value == 1:  # Button press
                button_name = button_map.get(event.code, f"Unknown ({event.code})")
                pedal_id = button_name.split()[0]
                gamepad_button = current_mapping.get(pedal_id, "Unknown")

                print(f"\n{'='*60}")
                print(f"DETECTED: {button_name}")
                print(f"CURRENTLY MAPPED TO: {gamepad_button}")
                print(f"{'='*60}")
                print("\nWhich physical pedal did you just press?")
                print("(e.g., leftmost, second from left, third from left, rightmost)")

    except KeyboardInterrupt:
        print("\n\nDone!")
        print("\nNow tell me how you want to remap the pedals.")

if __name__ == "__main__":
    main()
