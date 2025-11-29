#!/usr/bin/env python3
"""Test script to check if arrow keys are detected."""

import sys
import os
sys.path.insert(0, 'src')

from virtual_gamepad.keyboard_evdev import KeyboardListenerEvdev
import time
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%H:%M:%S',
    stream=sys.stdout
)

def on_press(key, keycode, keysym):
    print(f"KEY PRESSED: {key} (code: {keycode})")
    if key in ['up', 'down', 'left', 'right']:
        print(f"  *** ARROW KEY DETECTED: {key} ***")

def on_release(key, keycode, keysym):
    print(f"KEY RELEASED: {key} (code: {keycode})")

print("Starting arrow key test. Press arrow keys to test...")
print("Press Ctrl+C to exit\n")

listener = KeyboardListenerEvdev(on_press=on_press, on_release=on_release)
listener.start()

try:
    while True:
        time.sleep(0.1)
except KeyboardInterrupt:
    print("\nStopping...")
    listener.stop()