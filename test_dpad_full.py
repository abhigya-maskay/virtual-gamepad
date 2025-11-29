#!/usr/bin/env python3
"""Comprehensive D-pad test - check mapping and functionality."""

import time
import logging
from evdev import UInput, ecodes, InputDevice, list_devices, categorize
import sys
sys.path.insert(0, 'src')

from virtual_gamepad.mapper import KeyMapper
from virtual_gamepad.gamepad import VirtualGamepad

logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

def test_mapper():
    """Test that arrow keys are properly mapped."""
    logger.info("=== Testing Mapper Configuration ===")
    mapper = KeyMapper()

    arrow_keys = ['up', 'down', 'left', 'right']
    for key in arrow_keys:
        mapping = mapper.get_mapping(key)
        if mapping:
            logger.info(f"Arrow key '{key}' -> {mapping}")
            result = mapper.map_key_to_gamepad(key)
            if result:
                input_type, control_code, value = result
                logger.info(f"  Maps to: type={input_type}, code={control_code}, value={value}")
        else:
            logger.error(f"No mapping found for arrow key '{key}'!")

def test_gamepad_dpad():
    """Test D-pad functionality directly."""
    logger.info("\n=== Testing Virtual Gamepad D-pad ===")

    gamepad = VirtualGamepad("Test Gamepad")
    if not gamepad.create():
        logger.error("Failed to create virtual gamepad")
        return

    time.sleep(0.5)

    dpad_buttons = [
        (ecodes.BTN_DPAD_UP, "D-PAD UP"),
        (ecodes.BTN_DPAD_DOWN, "D-PAD DOWN"),
        (ecodes.BTN_DPAD_LEFT, "D-PAD LEFT"),
        (ecodes.BTN_DPAD_RIGHT, "D-PAD RIGHT")
    ]

    for button_code, button_name in dpad_buttons:
        logger.info(f"Testing {button_name} (code {button_code})...")
        # Press
        gamepad.press_button(button_code)
        time.sleep(0.2)
        # Release
        gamepad.release_button(button_code)
        time.sleep(0.2)

    gamepad.close()
    logger.info("D-pad test complete")

def test_keyboard_to_dpad():
    """Test full keyboard to D-pad conversion."""
    logger.info("\n=== Testing Keyboard to D-pad Conversion ===")

    gamepad = VirtualGamepad("Test Gamepad")
    mapper = KeyMapper()

    if not gamepad.create():
        logger.error("Failed to create virtual gamepad")
        return

    time.sleep(0.5)

    arrow_keys = ['up', 'down', 'left', 'right']

    for key in arrow_keys:
        logger.info(f"Simulating arrow key '{key}'...")

        # Get mapping
        result = mapper.map_key_to_gamepad(key)
        if result:
            input_type, control_code, value = result

            if input_type == 'button':
                # Press
                logger.info(f"  Pressing D-pad button {control_code}")
                gamepad.press_button(control_code)
                time.sleep(0.2)
                # Release
                logger.info(f"  Releasing D-pad button {control_code}")
                gamepad.release_button(control_code)
                time.sleep(0.2)
            else:
                logger.warning(f"  Arrow key '{key}' is not mapped as a button!")
        else:
            logger.error(f"  No mapping found for arrow key '{key}'!")

    gamepad.close()
    logger.info("Keyboard to D-pad test complete")

if __name__ == "__main__":
    test_mapper()
    test_gamepad_dpad()
    test_keyboard_to_dpad()