#!/usr/bin/env python3
"""Test D-pad arrow key functionality."""

import time
import logging
from evdev import UInput, ecodes, InputDevice, list_devices

logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

def find_virtual_gamepad():
    """Find the virtual gamepad device."""
    for path in list_devices():
        try:
            device = InputDevice(path)
            if "Virtual Gamepad" in device.name:
                return device
        except:
            pass
    return None

def monitor_gamepad():
    """Monitor gamepad events."""
    device = find_virtual_gamepad()
    if not device:
        logger.error("Virtual Gamepad not found. Make sure it's running.")
        return

    logger.info(f"Found Virtual Gamepad: {device.name} at {device.path}")
    logger.info("Monitoring D-pad events... Press arrow keys to test")
    logger.info("Press Ctrl+C to stop")

    dpad_names = {
        ecodes.BTN_DPAD_UP: "D-PAD UP",
        ecodes.BTN_DPAD_DOWN: "D-PAD DOWN",
        ecodes.BTN_DPAD_LEFT: "D-PAD LEFT",
        ecodes.BTN_DPAD_RIGHT: "D-PAD RIGHT"
    }

    try:
        for event in device.read_loop():
            if event.type == ecodes.EV_KEY and event.code in dpad_names:
                state = "PRESSED" if event.value == 1 else "RELEASED" if event.value == 0 else "HELD"
                logger.info(f"{dpad_names[event.code]} {state}")
    except KeyboardInterrupt:
        logger.info("Monitoring stopped")

if __name__ == "__main__":
    monitor_gamepad()