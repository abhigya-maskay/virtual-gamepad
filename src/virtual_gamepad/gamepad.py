#!/usr/bin/env python3
"""Virtual gamepad device creation and management using evdev."""

import time
import logging
from typing import Dict, Optional, Tuple
from evdev import UInput, AbsInfo, ecodes


class VirtualGamepad:
    """Manages a virtual gamepad device using uinput."""

    def __init__(self, name: str = "Virtual Gamepad"):
        """Initialize virtual gamepad with standard Xbox controller layout."""
        self.name = name
        self.device: Optional[UInput] = None
        self._button_state: Dict[int, bool] = {}
        self._axis_state: Dict[int, int] = {}
        self.logger = logging.getLogger(__name__)

        # Standard gamepad capabilities
        self.capabilities = {
            ecodes.EV_KEY: [
                ecodes.BTN_A,           # A button
                ecodes.BTN_B,           # B button
                ecodes.BTN_X,           # X button
                ecodes.BTN_Y,           # Y button
                ecodes.BTN_TL,          # Left shoulder
                ecodes.BTN_TR,          # Right shoulder
                ecodes.BTN_SELECT,      # Select/Back
                ecodes.BTN_START,       # Start
                ecodes.BTN_MODE,        # Guide/Home button
                ecodes.BTN_THUMBL,      # Left stick press
                ecodes.BTN_THUMBR,      # Right stick press
                ecodes.BTN_DPAD_UP,     # D-pad up
                ecodes.BTN_DPAD_DOWN,   # D-pad down
                ecodes.BTN_DPAD_LEFT,   # D-pad left
                ecodes.BTN_DPAD_RIGHT,  # D-pad right
            ],
            ecodes.EV_ABS: [
                # Left analog stick
                (ecodes.ABS_X, AbsInfo(value=0, min=-32768, max=32767, fuzz=0, flat=0, resolution=0)),
                (ecodes.ABS_Y, AbsInfo(value=0, min=-32768, max=32767, fuzz=0, flat=0, resolution=0)),

                # Right analog stick
                (ecodes.ABS_RX, AbsInfo(value=0, min=-32768, max=32767, fuzz=0, flat=0, resolution=0)),
                (ecodes.ABS_RY, AbsInfo(value=0, min=-32768, max=32767, fuzz=0, flat=0, resolution=0)),

                # Triggers
                (ecodes.ABS_Z, AbsInfo(value=0, min=0, max=255, fuzz=0, flat=0, resolution=0)),   # Left trigger
                (ecodes.ABS_RZ, AbsInfo(value=0, min=0, max=255, fuzz=0, flat=0, resolution=0)),  # Right trigger

                # HAT axes for D-pad (Steam expects this)
                (ecodes.ABS_HAT0X, AbsInfo(value=0, min=-1, max=1, fuzz=0, flat=0, resolution=0)),
                (ecodes.ABS_HAT0Y, AbsInfo(value=0, min=-1, max=1, fuzz=0, flat=0, resolution=0)),
            ]
        }

    def create(self) -> bool:
        """Create the virtual gamepad device."""
        try:
            self.device = UInput(self.capabilities, name=self.name, vendor=0x045e, product=0x028e)
            self.logger.info(f"Virtual gamepad '{self.name}' created successfully")
            time.sleep(0.1)  # Allow device to initialize
            return True
        except Exception as e:
            self.logger.error(f"Failed to create virtual gamepad: {e}")
            return False

    def close(self):
        """Close the virtual gamepad device."""
        if self.device:
            self.device.close()
            self.device = None
            self.logger.info(f"Virtual gamepad '{self.name}' closed")

    def press_button(self, button: int):
        """Press a button on the virtual gamepad."""
        if self.device and button in self.capabilities[ecodes.EV_KEY]:
            self.device.write(ecodes.EV_KEY, button, 1)
            self.device.syn()
            self._button_state[button] = True

    def release_button(self, button: int):
        """Release a button on the virtual gamepad."""
        if self.device and button in self.capabilities[ecodes.EV_KEY]:
            self.device.write(ecodes.EV_KEY, button, 0)
            self.device.syn()
            self._button_state[button] = False

    def set_axis(self, axis: int, value: int):
        """Set an analog axis value."""
        if self.device:
            # Find the axis in capabilities
            for abs_item in self.capabilities[ecodes.EV_ABS]:
                if isinstance(abs_item, tuple) and abs_item[0] == axis:
                    # Clamp value to axis limits
                    abs_info = abs_item[1]
                    value = max(abs_info.min, min(value, abs_info.max))

                    self.device.write(ecodes.EV_ABS, axis, value)
                    self.device.syn()
                    self._axis_state[axis] = value
                    break

    def reset_axes(self):
        """Reset all axes to neutral position."""
        if self.device:
            # Reset analog sticks to center
            self.set_axis(ecodes.ABS_X, 0)
            self.set_axis(ecodes.ABS_Y, 0)
            self.set_axis(ecodes.ABS_RX, 0)
            self.set_axis(ecodes.ABS_RY, 0)

            # Reset triggers to unpressed
            self.set_axis(ecodes.ABS_Z, 0)
            self.set_axis(ecodes.ABS_RZ, 0)

            # Reset HAT axes
            self.set_axis(ecodes.ABS_HAT0X, 0)
            self.set_axis(ecodes.ABS_HAT0Y, 0)

    def get_button_state(self, button: int) -> bool:
        """Get the current state of a button."""
        return self._button_state.get(button, False)

    def get_axis_state(self, axis: int) -> int:
        """Get the current value of an axis."""
        return self._axis_state.get(axis, 0)