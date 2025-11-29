#!/usr/bin/env python3
"""Joystick/Flight Stick input handler using evdev."""

import logging
from typing import Callable, Optional
from evdev import InputDevice, categorize, ecodes, list_devices
import threading


class JoystickListener:
    """Listens to joystick/flight stick input and maps to gamepad."""

    def __init__(self, gamepad, device_name_filter: str = "VKB", sensitivity: float = 2.0):
        """Initialize joystick listener.

        Args:
            gamepad: VirtualGamepad instance to send events to
            device_name_filter: String to filter device names (default: "VKB")
            sensitivity: Sensitivity multiplier (default: 2.0, higher = more sensitive)
        """
        self.gamepad = gamepad
        self.device_name_filter = device_name_filter
        self.device: Optional[InputDevice] = None
        self.logger = logging.getLogger(__name__)
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._trigger_pressed = False  # Track trigger button state for stick switching
        self.sensitivity = sensitivity  # Sensitivity multiplier for amplifying small movements

    def _find_device(self) -> Optional[InputDevice]:
        """Find the joystick device by name filter."""
        devices = [InputDevice(path) for path in list_devices()]

        for device in devices:
            if self.device_name_filter.lower() in device.name.lower():
                self.logger.info(f"Found joystick device: {device.name} at {device.path}")
                return device

        return None

    def start(self) -> bool:
        """Start listening to joystick input."""
        self.device = self._find_device()

        if not self.device:
            self.logger.warning(f"No joystick device found matching '{self.device_name_filter}'")
            return False

        # Log device capabilities
        caps = self.device.capabilities(verbose=True)
        self.logger.info(f"Joystick capabilities: {caps}")

        self._running = True
        self._thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._thread.start()

        return True

    def _listen_loop(self):
        """Main event listening loop."""
        self.logger.info("Joystick listener started")

        try:
            for event in self.device.read_loop():
                if not self._running:
                    break

                # Handle absolute axis events
                if event.type == ecodes.EV_ABS:
                    self._handle_axis_event(event)
                # Handle button events (for trigger-based stick switching)
                elif event.type == ecodes.EV_KEY:
                    self._handle_button_event(event)

        except Exception as e:
            if self._running:
                self.logger.error(f"Error in joystick listener: {e}")

    def _handle_button_event(self, event):
        """Handle joystick button events for stick switching and gamepad buttons."""
        # BTN_TRIGGER is the main trigger button on most flight sticks
        if event.code == ecodes.BTN_TRIGGER:
            if event.value == 1:  # Button pressed
                self._trigger_pressed = True
                # Zero out left stick when switching to right stick
                self.gamepad.set_axis(ecodes.ABS_X, 0)
                self.gamepad.set_axis(ecodes.ABS_Y, 0)
                self.logger.info("Trigger pressed: switching to right analog stick")
            elif event.value == 0:  # Button released
                self._trigger_pressed = False
                # Zero out right stick when switching back to left stick
                self.gamepad.set_axis(ecodes.ABS_RX, 0)
                self.gamepad.set_axis(ecodes.ABS_RY, 0)
                self.logger.info("Trigger released: switching to left analog stick")

        # BTN_TOP -> Start button
        elif event.code == ecodes.BTN_TOP:
            if event.value == 1:
                self.gamepad.press_button(ecodes.BTN_START)
                self.logger.info("Start button pressed")
            else:
                self.gamepad.release_button(ecodes.BTN_START)
                self.logger.debug("Start button released")

        # BTN_THUMB -> Select button
        elif event.code == ecodes.BTN_THUMB:
            if event.value == 1:
                self.gamepad.press_button(ecodes.BTN_SELECT)
                self.logger.info("Select button pressed")
            else:
                self.gamepad.release_button(ecodes.BTN_SELECT)
                self.logger.debug("Select button released")

    def _handle_axis_event(self, event):
        """Handle joystick axis events and map to virtual gamepad sticks.

        Maps to left stick by default, or right stick when trigger is held.
        """
        # Get axis information
        axis_code = event.code
        axis_value = event.value

        # Get the axis capabilities to normalize the value
        abs_info = self.device.absinfo(axis_code)

        # Normalize the axis value from device range to -1.0 to 1.0
        device_range = abs_info.max - abs_info.min
        normalized = ((axis_value - abs_info.min) / device_range) * 2.0 - 1.0  # -1.0 to 1.0

        # Apply sensitivity multiplier for amplification (no dead zone)
        # This amplifies small movements while clamping to valid range
        amplified = normalized * self.sensitivity
        amplified = max(-1.0, min(1.0, amplified))  # Clamp to -1.0 to 1.0

        # Convert to gamepad range (-32767 to 32767)
        gamepad_value = int(amplified * 32767)

        # Map joystick axes based on trigger state
        # Most joysticks use ABS_X and ABS_Y for main stick
        if axis_code == ecodes.ABS_X:
            if self._trigger_pressed:
                # Trigger held: X axis -> right stick X
                self.gamepad.set_axis(ecodes.ABS_RX, gamepad_value)
                self.logger.debug(f"Joystick X (right): {axis_value} -> {gamepad_value}")
            else:
                # Normal: X axis -> left stick X
                self.gamepad.set_axis(ecodes.ABS_X, gamepad_value)
                self.logger.debug(f"Joystick X (left): {axis_value} -> {gamepad_value}")

        elif axis_code == ecodes.ABS_Y:
            if self._trigger_pressed:
                # Trigger held: Y axis -> right stick Y
                self.gamepad.set_axis(ecodes.ABS_RY, gamepad_value)
                self.logger.debug(f"Joystick Y (right): {axis_value} -> {gamepad_value}")
            else:
                # Normal: Y axis -> left stick Y
                self.gamepad.set_axis(ecodes.ABS_Y, gamepad_value)
                self.logger.debug(f"Joystick Y (left): {axis_value} -> {gamepad_value}")

    def stop(self):
        """Stop listening to joystick input."""
        if not self._running:
            return

        self._running = False

        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)

        if self.device:
            self.device.close()
            self.device = None

        self.logger.info("Joystick listener stopped")
