#!/usr/bin/env python3
"""Automated test for arrow key functionality."""

import sys
import os
import time
import threading
sys.path.insert(0, 'src')

from virtual_gamepad.gamepad import VirtualGamepad
from virtual_gamepad.mapper import KeyMapper
from evdev import ecodes

def test_arrow_keys():
    """Test arrow key mappings."""
    print("Testing arrow key mappings...")

    # Create mapper and gamepad
    mapper = KeyMapper("config.yaml")
    gamepad = VirtualGamepad()

    # Create virtual gamepad device
    if not gamepad.create():
        print("ERROR: Failed to create virtual gamepad device")
        print("Make sure you have permission to access /dev/uinput")
        return False

    print("\nTesting arrow key mappings:")

    # Test each arrow key
    arrow_keys = {
        'up': (ecodes.KEY_UP, 'dpad_up'),
        'down': (ecodes.KEY_DOWN, 'dpad_down'),
        'left': (ecodes.KEY_LEFT, 'dpad_left'),
        'right': (ecodes.KEY_RIGHT, 'dpad_right')
    }

    all_passed = True

    for key_name, (keycode, expected_control) in arrow_keys.items():
        print(f"\n{key_name.upper()} arrow key:")
        print(f"  - Keycode: {keycode}")

        # Test if mapping exists
        mapping_result = mapper.map_key_to_gamepad(key_name)

        if not mapping_result:
            print(f"  ❌ No mapping found for '{key_name}' key!")
            all_passed = False
            continue

        input_type, control_code, value = mapping_result
        print(f"  - Mapped to: {control_code} (type: {input_type})")

        if control_code != expected_control:
            print(f"  ❌ Expected {expected_control} but got {control_code}")
            all_passed = False
            continue

        if input_type != 'button':
            print(f"  ❌ Expected type 'button' but got '{input_type}'")
            all_passed = False
            continue

        # Test pressing the button
        try:
            gamepad.press_button(control_code)
            time.sleep(0.1)
            gamepad.release_button(control_code)
            print(f"  ✓ Successfully pressed and released {control_code}")
        except Exception as e:
            print(f"  ❌ Failed to press button: {e}")
            all_passed = False

    # Check if arrow keys are in the evdev keyboard mapping
    print("\n\nChecking evdev keyboard listener mappings:")
    from virtual_gamepad.keyboard_evdev import KeyboardListenerEvdev

    listener = KeyboardListenerEvdev()
    expected_evdev_codes = {
        ecodes.KEY_UP: 'up',
        ecodes.KEY_DOWN: 'down',
        ecodes.KEY_LEFT: 'left',
        ecodes.KEY_RIGHT: 'right'
    }

    for code, name in expected_evdev_codes.items():
        if code in listener.key_names and listener.key_names[code] == name:
            print(f"  ✓ {name}: keycode {code} correctly mapped")
        else:
            actual = listener.key_names.get(code, "NOT MAPPED")
            print(f"  ❌ {name}: keycode {code} -> expected '{name}', got '{actual}'")
            all_passed = False

    # Cleanup
    gamepad.close()

    print("\n" + "="*50)
    if all_passed:
        print("✓ ALL ARROW KEY TESTS PASSED")
    else:
        print("❌ SOME ARROW KEY TESTS FAILED")

    return all_passed

def test_simulated_key_events():
    """Test with simulated key events using uinput."""
    print("\n\nTesting with simulated key events...")

    try:
        from evdev import UInput, ecodes as e

        # Create a virtual keyboard for testing
        ui = UInput()

        # Start the virtual gamepad in a thread
        from virtual_gamepad.main import VirtualGamepadController

        controller = VirtualGamepadController(verbose=True)

        def run_controller():
            controller.start()

        controller_thread = threading.Thread(target=run_controller)
        controller_thread.daemon = True
        controller_thread.start()

        # Give it time to initialize
        time.sleep(2)

        print("Simulating arrow key presses...")

        # Simulate arrow key presses
        for key_name, keycode in [('UP', e.KEY_UP), ('DOWN', e.KEY_DOWN),
                                   ('LEFT', e.KEY_LEFT), ('RIGHT', e.KEY_RIGHT)]:
            print(f"  Simulating {key_name} key press...")
            ui.write(e.EV_KEY, keycode, 1)  # Press
            ui.syn()
            time.sleep(0.1)
            ui.write(e.EV_KEY, keycode, 0)  # Release
            ui.syn()
            time.sleep(0.1)

        # Cleanup
        controller.stop()
        ui.close()

        print("  ✓ Simulated key events completed")

    except Exception as e:
        print(f"  ❌ Could not test with simulated events: {e}")
        print("  Note: This requires additional permissions")

if __name__ == "__main__":
    # First test the mappings
    success = test_arrow_keys()

    # Optionally test with simulated events (may require additional permissions)
    # test_simulated_key_events()

    sys.exit(0 if success else 1)