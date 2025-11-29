#!/usr/bin/env python3
"""Keyboard input capture using evdev (works with Wayland)."""

import logging
import threading
import select
from typing import Callable, Dict, Optional, Set, List
from evdev import InputDevice, categorize, ecodes, list_devices


class KeyboardListenerEvdev:
    """Captures keyboard events using evdev."""

    def __init__(self, on_press: Optional[Callable] = None, on_release: Optional[Callable] = None):
        """Initialize keyboard listener with callbacks."""
        self.on_press = on_press
        self.on_release = on_release
        self._running = False
        self._thread = None
        self._pressed_keys: Set[int] = set()
        self.logger = logging.getLogger(__name__)
        self.devices: List[InputDevice] = []

        # Map of keycodes to readable names
        self.key_names = {
            ecodes.KEY_W: 'w', ecodes.KEY_A: 'a', ecodes.KEY_S: 's', ecodes.KEY_D: 'd',
            ecodes.KEY_T: 't',
            ecodes.KEY_UP: 'up', ecodes.KEY_DOWN: 'down', ecodes.KEY_LEFT: 'left', ecodes.KEY_RIGHT: 'right',
            ecodes.KEY_SPACE: 'space', ecodes.KEY_ENTER: 'enter',
            ecodes.KEY_LEFTSHIFT: 'shift_l', ecodes.KEY_RIGHTSHIFT: 'shift_r',
            ecodes.KEY_LEFTCTRL: 'ctrl_l', ecodes.KEY_RIGHTCTRL: 'ctrl_r',
            ecodes.KEY_TAB: 'tab', ecodes.KEY_ESC: 'escape',
            ecodes.KEY_Q: 'q', ecodes.KEY_E: 'e', ecodes.KEY_R: 'r', ecodes.KEY_F: 'f',
            ecodes.KEY_H: 'h', ecodes.KEY_O: 'o',
            ecodes.KEY_Y: 'y', ecodes.KEY_U: 'u',
            ecodes.KEY_L: 'l', ecodes.KEY_C: 'c',
            ecodes.KEY_N: 'n', ecodes.KEY_G: 'g',
            ecodes.KEY_V: 'v', ecodes.KEY_Z: 'z', ecodes.KEY_X: 'x',
            ecodes.KEY_1: '1', ecodes.KEY_2: '2', ecodes.KEY_3: '3', ecodes.KEY_4: '4',
            ecodes.KEY_I: 'i', ecodes.KEY_J: 'j', ecodes.KEY_K: 'k',
            ecodes.KEY_HOME: 'home', ecodes.KEY_END: 'end',
            ecodes.KEY_LEFTBRACE: '[', ecodes.KEY_RIGHTBRACE: ']',
            ecodes.KEY_SLASH: '/', ecodes.KEY_BACKSLASH: '\\',
            ecodes.KEY_SEMICOLON: ';', ecodes.KEY_APOSTROPHE: "'",
            ecodes.KEY_COMMA: ',', ecodes.KEY_DOT: '.',
            ecodes.KEY_MINUS: '-', ecodes.KEY_EQUAL: '=',
            ecodes.KEY_GRAVE: '`',
            ecodes.KEY_0: '0', ecodes.KEY_5: '5', ecodes.KEY_6: '6',
            ecodes.KEY_7: '7', ecodes.KEY_8: '8', ecodes.KEY_9: '9',
        }

    def _find_keyboards(self) -> List[InputDevice]:
        """Find all keyboard devices."""
        devices = []
        for path in list_devices():
            try:
                device = InputDevice(path)
                capabilities = device.capabilities()
                # Check if this is a keyboard (has KEY events and common keys)
                if ecodes.EV_KEY in capabilities:
                    keys = capabilities[ecodes.EV_KEY]
                    # Check for common keyboard keys
                    if ecodes.KEY_A in keys and ecodes.KEY_SPACE in keys:
                        devices.append(device)
                        self.logger.info(f"Found keyboard device: {device.name} at {device.path}")
            except Exception as e:
                self.logger.debug(f"Could not access device {path}: {e}")
        return devices

    def _monitor_devices(self):
        """Monitor keyboard devices for input events."""
        while self._running:
            if not self.devices:
                self.logger.warning("No keyboard devices found, retrying...")
                import time
                time.sleep(1)
                self.devices = self._find_keyboards()
                continue

            try:
                # Use select to monitor multiple devices
                r, w, x = select.select(self.devices, [], [], 1)

                for device in r:
                    try:
                        for event in device.read():
                            if event.type == ecodes.EV_KEY:
                                keycode = event.code
                                key_name = self.key_names.get(keycode, f"key_{keycode}")

                                if event.value == 1:  # Key press
                                    self.logger.debug(f"Key pressed - name: {key_name}, keycode: {keycode}")
                                    if keycode not in self._pressed_keys:
                                        self._pressed_keys.add(keycode)
                                        if self.on_press:
                                            self.logger.debug(f"Calling on_press callback for {key_name}")
                                            self.on_press(key_name, keycode, keycode)

                                elif event.value == 0:  # Key release
                                    self.logger.debug(f"Key released - name: {key_name}, keycode: {keycode}")
                                    if keycode in self._pressed_keys:
                                        self._pressed_keys.remove(keycode)
                                        if self.on_release:
                                            self.on_release(key_name, keycode, keycode)
                    except OSError:
                        # Device disconnected
                        self.logger.warning(f"Device {device.name} disconnected")
                        self.devices.remove(device)
                        device.close()

            except Exception as e:
                self.logger.error(f"Error monitoring devices: {e}")
                import time
                time.sleep(0.1)

    def start(self):
        """Start listening for keyboard events."""
        if self._running:
            return

        self._running = True

        # Find keyboard devices
        self.devices = self._find_keyboards()
        if not self.devices:
            self.logger.warning("No keyboard devices found. You may need to run with sudo or add your user to the 'input' group")
            # Continue anyway - devices might connect later

        # Start monitoring in a separate thread
        self._thread = threading.Thread(target=self._monitor_devices)
        self._thread.daemon = True
        self._thread.start()
        self.logger.info("Keyboard listener (evdev) started")

    def stop(self):
        """Stop listening for keyboard events."""
        if not self._running:
            return

        self._running = False

        # Close all devices
        for device in self.devices:
            try:
                device.close()
            except:
                pass

        # Wait for thread to finish
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)

        self._pressed_keys.clear()
        self.logger.info("Keyboard listener (evdev) stopped")

    def is_pressed(self, keycode: int) -> bool:
        """Check if a key is currently pressed."""
        return keycode in self._pressed_keys