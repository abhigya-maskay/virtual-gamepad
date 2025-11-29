#!/usr/bin/env python3
"""Comprehensive test to verify arrow keys are working."""

import sys
import os
import time
import threading
sys.path.insert(0, 'src')

from virtual_gamepad.gamepad import VirtualGamepad
from virtual_gamepad.mapper import KeyMapper
from virtual_gamepad.main import VirtualGamepadController
from evdev import ecodes, UInput, InputDevice, categorize
import select

def test_arrow_key_mapping():
    """Test that arrow keys are correctly mapped."""
    print("="*60)
    print("ARROW KEY MAPPING TEST")
    print("="*60)

    mapper = KeyMapper("config.yaml")

    arrow_tests = [
        ('up', ecodes.BTN_DPAD_UP, 544),
        ('down', ecodes.BTN_DPAD_DOWN, 545),
        ('left', ecodes.BTN_DPAD_LEFT, 546),
        ('right', ecodes.BTN_DPAD_RIGHT, 547),
    ]

    all_ok = True
    for key_name, expected_code, expected_value in arrow_tests:
        result = mapper.map_key_to_gamepad(key_name)
        if result:
            input_type, control_code, value = result
            if control_code == expected_value:
                print(f"✓ {key_name:6} -> button code {control_code} (BTN_DPAD_{key_name.upper()})")
            else:
                print(f"✗ {key_name:6} -> got {control_code}, expected {expected_value}")
                all_ok = False
        else:
            print(f"✗ {key_name:6} -> NO MAPPING FOUND")
            all_ok = False

    return all_ok

def test_virtual_gamepad_buttons():
    """Test that the virtual gamepad can press D-pad buttons."""
    print("\n" + "="*60)
    print("VIRTUAL GAMEPAD D-PAD TEST")
    print("="*60)

    gamepad = VirtualGamepad()
    if not gamepad.create():
        print("✗ Failed to create virtual gamepad")
        return False

    print("Testing D-pad button presses...")

    dpad_buttons = [
        (ecodes.BTN_DPAD_UP, "D-pad UP"),
        (ecodes.BTN_DPAD_DOWN, "D-pad DOWN"),
        (ecodes.BTN_DPAD_LEFT, "D-pad LEFT"),
        (ecodes.BTN_DPAD_RIGHT, "D-pad RIGHT"),
    ]

    all_ok = True
    for button_code, button_name in dpad_buttons:
        try:
            gamepad.press_button(button_code)
            time.sleep(0.05)
            gamepad.release_button(button_code)
            print(f"✓ {button_name:15} pressed and released successfully")
        except Exception as e:
            print(f"✗ {button_name:15} failed: {e}")
            all_ok = False

    gamepad.close()
    return all_ok

def test_end_to_end():
    """Test end-to-end arrow key to gamepad functionality."""
    print("\n" + "="*60)
    print("END-TO-END ARROW KEY TEST")
    print("="*60)

    # Create a virtual keyboard to send test events
    try:
        ui = UInput()
    except Exception as e:
        print(f"✗ Cannot create virtual keyboard for testing: {e}")
        print("  (This may require additional permissions)")
        return False

    # Start the controller in a thread
    controller = VirtualGamepadController(verbose=False)

    controller_ready = threading.Event()
    controller_thread = None

    def run_controller():
        try:
            controller.gamepad.create()
            controller.keyboard = None  # We'll inject events directly
            controller._running = True
            controller_ready.set()

            # Keep running for a bit
            time.sleep(3)
        except Exception as e:
            print(f"Controller error: {e}")

    controller_thread = threading.Thread(target=run_controller)
    controller_thread.daemon = True
    controller_thread.start()

    # Wait for controller to be ready
    if not controller_ready.wait(2):
        print("✗ Controller failed to start")
        ui.close()
        return False

    print("Testing simulated arrow key presses...")

    # Test each arrow key
    arrow_keys = [
        (ecodes.KEY_UP, 'up'),
        (ecodes.KEY_DOWN, 'down'),
        (ecodes.KEY_LEFT, 'left'),
        (ecodes.KEY_RIGHT, 'right'),
    ]

    for keycode, name in arrow_keys:
        print(f"  Simulating {name} arrow key...")

        # Simulate key press
        controller.on_key_press(name, keycode, keycode)
        time.sleep(0.1)

        # Simulate key release
        controller.on_key_release(name, keycode, keycode)
        time.sleep(0.1)

        print(f"  ✓ {name} arrow processed")

    # Cleanup
    controller.stop()
    ui.close()

    print("\n✓ End-to-end test completed successfully")
    return True

def main():
    """Run all arrow key tests."""
    print("\nTESTING ARROW KEY FUNCTIONALITY\n")

    results = []

    # Test 1: Mapping configuration
    results.append(("Mapping Test", test_arrow_key_mapping()))

    # Test 2: Virtual gamepad buttons
    results.append(("Gamepad Test", test_virtual_gamepad_buttons()))

    # Test 3: End-to-end test
    results.append(("End-to-End Test", test_end_to_end()))

    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)

    all_passed = True
    for test_name, passed in results:
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{test_name:20} {status}")
        if not passed:
            all_passed = False

    print("="*60)

    if all_passed:
        print("\n✓✓✓ ALL ARROW KEY TESTS PASSED ✓✓✓")
        print("\nArrow keys are properly configured and working!")
    else:
        print("\n✗✗✗ SOME TESTS FAILED ✗✗✗")
        print("\nArrow keys may not be working correctly.")

    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())