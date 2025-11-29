#!/usr/bin/env python3
"""Foot pedal input capture and handling using evdev."""

import logging
from typing import Callable, Optional, Set
import evdev
from evdev import InputDevice, categorize, ecodes
import threading


class FootPedalListener:
    """Captures foot pedal button events using evdev."""

    def __init__(self, on_press: Optional[Callable] = None, on_release: Optional[Callable] = None, device_path: Optional[str] = None):
        """
        Initialize foot pedal listener with callbacks.

        Args:
            on_press: Callback for button press events (button_name, button_code)
            on_release: Callback for button release events (button_name, button_code)
            device_path: Path to foot pedal device (default: auto-detect Philips pedal)
        """
        self.on_press = on_press
        self.on_release = on_release
        self.device = None
        self.device_path = device_path
        self._running = False
        self._thread = None
        self._pressed_buttons: Set[int] = set()
        self.logger = logging.getLogger(__name__)

        # Map foot pedal button codes to readable names
        self.button_names = {
            ecodes.BTN_TRIGGER: 'pedal_1',  # Button 1
            ecodes.BTN_THUMB: 'pedal_2',    # Button 2
            ecodes.BTN_THUMB2: 'pedal_3',   # Button 3
            ecodes.BTN_TOP: 'pedal_4',      # Button 4
        }

    def _find_foot_pedal(self) -> Optional[str]:
        """Find the Philips foot pedal device."""
        devices = [evdev.InputDevice(path) for path in evdev.list_devices()]

        for device in devices:
            if "philips" in device.name.lower() or "foot" in device.name.lower():
                self.logger.info(f"Found foot pedal: {device.name} at {device.path}")
                return device.path

        return None

    def start(self):
        """Start listening for foot pedal button events."""
        if self._running:
            return

        # Find or use specified device
        if not self.device_path:
            self.device_path = self._find_foot_pedal()

        if not self.device_path:
            self.logger.error("Could not find Philips foot pedal device")
            self.logger.error("Available devices:")
            for path in evdev.list_devices():
                dev = evdev.InputDevice(path)
                self.logger.error(f"  {path}: {dev.name}")
            return False

        try:
            self.device = InputDevice(self.device_path)
            self.logger.info(f"Opened foot pedal device: {self.device.name}")
        except Exception as e:
            self.logger.error(f"Failed to open foot pedal device: {e}")
            return False

        self._running = True

        # Start listening in a separate thread
        self._thread = threading.Thread(target=self._run_listener)
        self._thread.daemon = True
        self._thread.start()
        self.logger.info("Foot pedal listener started")
        return True

    def _run_listener(self):
        """Run the event listener loop."""
        try:
            for event in self.device.read_loop():
                if not self._running:
                    break

                # Only process button events
                if event.type == ecodes.EV_KEY:
                    button_code = event.code
                    button_name = self.button_names.get(button_code, f"pedal_unknown_{button_code}")

                    if event.value == 1:  # Button press
                        if button_code not in self._pressed_buttons:
                            self._pressed_buttons.add(button_code)
                            if self.on_press:
                                self.logger.debug(f"Foot pedal button pressed: {button_name} (code {button_code})")
                                # Call with button_name and button_code
                                self.on_press(button_name, button_code, button_code)

                    elif event.value == 0:  # Button release
                        if button_code in self._pressed_buttons:
                            self._pressed_buttons.remove(button_code)
                            if self.on_release:
                                self.logger.debug(f"Foot pedal button released: {button_name} (code {button_code})")
                                # Call with button_name and button_code
                                self.on_release(button_name, button_code, button_code)

        except Exception as e:
            if self._running:
                self.logger.error(f"Foot pedal listener error: {e}")
                import traceback
                self.logger.error(traceback.format_exc())
        finally:
            self._running = False

    def stop(self):
        """Stop listening for foot pedal events."""
        if not self._running:
            return

        self._running = False

        # Wait for thread to finish
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)

        # Close device
        if self.device:
            try:
                self.device.close()
            except:
                pass

        self._pressed_buttons.clear()
        self.logger.info("Foot pedal listener stopped")

    def is_pressed(self, button_code: int) -> bool:
        """Check if a button is currently pressed."""
        return button_code in self._pressed_buttons
