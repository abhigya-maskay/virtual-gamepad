#!/usr/bin/env python3
"""Send arrow key events directly using evdev."""

import time
from evdev import UInput, ecodes, InputDevice, list_devices

def find_keyboard():
    """Find a keyboard device."""
    for path in list_devices():
        try:
            device = InputDevice(path)
            capabilities = device.capabilities()
            if ecodes.EV_KEY in capabilities:
                keys = capabilities[ecodes.EV_KEY]
                if ecodes.KEY_UP in keys and ecodes.KEY_DOWN in keys:
                    return device
        except:
            pass
    return None

def send_arrow_keys():
    """Send arrow key events."""
    # Create a virtual keyboard to send events
    capabilities = {
        ecodes.EV_KEY: [
            ecodes.KEY_UP,
            ecodes.KEY_DOWN,
            ecodes.KEY_LEFT,
            ecodes.KEY_RIGHT
        ]
    }

    ui = UInput(capabilities, name='Test Keyboard')
    time.sleep(0.5)  # Let device initialize

    print("Sending arrow key events...")

    keys = [
        (ecodes.KEY_UP, "UP"),
        (ecodes.KEY_DOWN, "DOWN"),
        (ecodes.KEY_LEFT, "LEFT"),
        (ecodes.KEY_RIGHT, "RIGHT")
    ]

    for key_code, key_name in keys:
        print(f"Pressing {key_name} arrow...")
        # Press
        ui.write(ecodes.EV_KEY, key_code, 1)
        ui.syn()
        time.sleep(0.5)
        # Release
        ui.write(ecodes.EV_KEY, key_code, 0)
        ui.syn()
        time.sleep(0.5)

    ui.close()
    print("Test complete!")

if __name__ == "__main__":
    send_arrow_keys()