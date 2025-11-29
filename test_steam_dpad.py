#!/usr/bin/env python3
"""Test D-pad functionality for Steam games - checks both button and HAT axes."""

import time
from evdev import InputDevice, ecodes, list_devices, categorize
import logging
import sys

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)

def find_gamepad():
    """Find the virtual gamepad device."""
    devices = [InputDevice(path) for path in list_devices()]
    for device in devices:
        if "Virtual Gamepad" in device.name:
            return device
    return None

def monitor_gamepad():
    """Monitor gamepad events to verify D-pad functionality."""
    gamepad = find_gamepad()

    if not gamepad:
        logger.error("Virtual gamepad not found! Make sure it's running.")
        return

    logger.info(f"Found gamepad: {gamepad.name}")
    logger.info("Monitoring for D-pad events (both buttons and HAT axes)...")
    logger.info("Press arrow keys on your keyboard to test D-pad")
    logger.info("Press Ctrl+C to stop\n")

    button_names = {
        ecodes.BTN_DPAD_UP: "BTN_DPAD_UP",
        ecodes.BTN_DPAD_DOWN: "BTN_DPAD_DOWN",
        ecodes.BTN_DPAD_LEFT: "BTN_DPAD_LEFT",
        ecodes.BTN_DPAD_RIGHT: "BTN_DPAD_RIGHT"
    }

    hat_names = {
        ecodes.ABS_HAT0X: "HAT0X",
        ecodes.ABS_HAT0Y: "HAT0Y"
    }

    try:
        for event in gamepad.read_loop():
            # Check for D-pad button events
            if event.type == ecodes.EV_KEY and event.code in button_names:
                state = "pressed" if event.value == 1 else "released"
                logger.info(f"BUTTON: {button_names[event.code]} {state}")

            # Check for HAT axis events
            elif event.type == ecodes.EV_ABS and event.code in hat_names:
                direction = ""
                if event.code == ecodes.ABS_HAT0X:
                    if event.value == -1:
                        direction = " (LEFT)"
                    elif event.value == 1:
                        direction = " (RIGHT)"
                    elif event.value == 0:
                        direction = " (CENTER)"
                elif event.code == ecodes.ABS_HAT0Y:
                    if event.value == -1:
                        direction = " (UP)"
                    elif event.value == 1:
                        direction = " (DOWN)"
                    elif event.value == 0:
                        direction = " (CENTER)"

                logger.info(f"HAT AXIS: {hat_names[event.code]} = {event.value}{direction}")

    except KeyboardInterrupt:
        logger.info("\nStopping monitor...")
    except Exception as e:
        logger.error(f"Error: {e}")

if __name__ == "__main__":
    monitor_gamepad()