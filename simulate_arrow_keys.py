#!/usr/bin/env python3
"""Simulate arrow key presses to test D-pad."""

import time
import subprocess
import sys

def press_key(key):
    """Simulate a key press using xdotool."""
    subprocess.run(['xdotool', 'key', key], check=False)
    time.sleep(0.5)

print("Testing arrow keys (D-pad)...")
print("This will simulate pressing arrow keys")
print()

keys = ['Up', 'Down', 'Left', 'Right']

for key in keys:
    print(f"Pressing {key} arrow key...")
    press_key(key)
    time.sleep(0.5)

print("Test complete!")