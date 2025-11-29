#!/usr/bin/env python3
"""Test script to detect ALL keyboard input and show keycodes."""

import sys
import os
sys.path.insert(0, 'src')

from virtual_gamepad.keyboard_evdev import KeyboardListenerEvdev
import time

def on_press(key, keycode, keysym):
    print(f"PRESS: key='{key}' keycode={keycode}")

def on_release(key, keycode, keysym):
    print(f"RELEASE: key='{key}' keycode={keycode}")

print("Press ANY key to see its code. Looking especially for arrow keys...")
print("Standard arrow key codes should be: UP=103, DOWN=108, LEFT=105, RIGHT=106")
print("Press Ctrl+C to exit\n")

listener = KeyboardListenerEvdev(on_press=on_press, on_release=on_release)
listener.start()

try:
    while True:
        time.sleep(0.1)
except KeyboardInterrupt:
    print("\nStopping...")
    listener.stop()