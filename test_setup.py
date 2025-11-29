#!/usr/bin/env python3
"""Test script to verify the virtual gamepad setup."""

import sys
import os

def test_imports():
    """Test if all required modules can be imported."""
    print("Testing imports...")

    try:
        import evdev
        print("✓ evdev imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import evdev: {e}")
        return False

    try:
        from Xlib import X, display
        print("✓ python-xlib imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import Xlib: {e}")
        return False

    try:
        import yaml
        print("✓ yaml imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import yaml: {e}")
        return False

    return True


def test_uinput_access():
    """Test if /dev/uinput is accessible."""
    print("\nTesting /dev/uinput access...")

    if not os.path.exists("/dev/uinput"):
        print("✗ /dev/uinput does not exist")
        print("  Try: sudo modprobe uinput")
        return False

    if os.access("/dev/uinput", os.W_OK):
        print("✓ /dev/uinput is writable")
        return True
    else:
        print("✗ /dev/uinput is not writable")
        print("  Try one of these:")
        print("  - sudo usermod -a -G input $USER (then re-login)")
        print("  - Run with sudo (not recommended)")
        return False


def test_x11_display():
    """Test if X11 display is available."""
    print("\nTesting X11 display...")

    try:
        from Xlib import display
        d = display.Display()
        print(f"✓ X11 display available: {d.get_display_name()}")
        d.close()
        return True
    except Exception as e:
        print(f"✗ X11 display not available: {e}")
        print("  Make sure you're running in an X11 session")
        return False


def test_virtual_gamepad_import():
    """Test if virtual_gamepad modules can be imported."""
    print("\nTesting virtual_gamepad modules...")

    # Add src to path
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

    modules_ok = True

    try:
        from virtual_gamepad.gamepad import VirtualGamepad
        print("✓ gamepad module imported")
    except ImportError as e:
        print(f"✗ Failed to import gamepad: {e}")
        modules_ok = False

    try:
        from virtual_gamepad.keyboard import KeyboardListener
        print("✓ keyboard module imported")
    except ImportError as e:
        print(f"✗ Failed to import keyboard: {e}")
        modules_ok = False

    try:
        from virtual_gamepad.mapper import KeyMapper
        print("✓ mapper module imported")
    except ImportError as e:
        print(f"✗ Failed to import mapper: {e}")
        modules_ok = False

    try:
        from virtual_gamepad.main import VirtualGamepadController
        print("✓ main module imported")
    except ImportError as e:
        print(f"✗ Failed to import main: {e}")
        modules_ok = False

    return modules_ok


def main():
    """Run all tests."""
    print("Virtual Gamepad Setup Test")
    print("=" * 40)

    all_ok = True

    if not test_imports():
        all_ok = False

    if not test_uinput_access():
        all_ok = False

    if not test_x11_display():
        all_ok = False

    if not test_virtual_gamepad_import():
        all_ok = False

    print("\n" + "=" * 40)
    if all_ok:
        print("✓ All tests passed! You're ready to run the virtual gamepad.")
        print("\nRun with: python -m virtual_gamepad.main")
        return 0
    else:
        print("✗ Some tests failed. Please fix the issues above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())