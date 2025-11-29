#!/usr/bin/env python3
"""Key-to-gamepad mapping system."""

from typing import Dict, Any, Optional, Tuple
from evdev import ecodes
import yaml
import os


class KeyMapper:
    """Maps keyboard inputs to gamepad controls."""

    # Default key mappings
    DEFAULT_MAPPINGS = {
        # Movement - Left stick (now handled by joystick)
        # Removed WASD mappings - use joystick for left analog stick

        # Camera - Right stick
        'i': {'type': 'axis', 'control': 'right_y', 'value': -32767},  # Look up
        'k': {'type': 'axis', 'control': 'right_y', 'value': 32767},   # Look down
        'j': {'type': 'axis', 'control': 'right_x', 'value': -32767},  # Look left
        'l': {'type': 'axis', 'control': 'right_x', 'value': 32767},   # Look right

        # Action buttons
        'r': {'type': 'button', 'control': 'a'},           # A button
        's': {'type': 'button', 'control': 'b'},           # B button
        'm': {'type': 'button', 'control': 'x'},           # X button
        'd': {'type': 'button', 'control': 'y'},           # Y button

        # Shoulder buttons and triggers
        'q': {'type': 'button', 'control': 'lb'},          # Left shoulder
        'f': {'type': 'button', 'control': 'rb'},          # Right shoulder
        'ctrl_l': {'type': 'trigger', 'control': 'lt', 'value': 255},  # Left trigger
        '1': {'type': 'trigger', 'control': 'rt', 'value': 255},       # Right trigger

        # D-pad
        'up': {'type': 'button', 'control': 'dpad_up'},
        'down': {'type': 'button', 'control': 'dpad_down'},
        'left': {'type': 'button', 'control': 'dpad_left'},
        'right': {'type': 'button', 'control': 'dpad_right'},

        # Menu buttons
        'tab': {'type': 'button', 'control': 'select'},
        'enter': {'type': 'button', 'control': 'start'},
        'escape': {'type': 'button', 'control': 'guide'},

        # Stick clicks
        '3': {'type': 'button', 'control': 'ls'},          # Left stick click
        '4': {'type': 'button', 'control': 'rs'},          # Right stick click
    }

    # Control name to evdev code mapping
    CONTROL_MAP = {
        # Buttons
        'a': ecodes.BTN_A,
        'b': ecodes.BTN_B,
        'x': ecodes.BTN_X,
        'y': ecodes.BTN_Y,
        'lb': ecodes.BTN_TL,
        'rb': ecodes.BTN_TR,
        'select': ecodes.BTN_SELECT,
        'start': ecodes.BTN_START,
        'guide': ecodes.BTN_MODE,
        'ls': ecodes.BTN_THUMBL,
        'rs': ecodes.BTN_THUMBR,
        'dpad_up': ecodes.BTN_DPAD_UP,
        'dpad_down': ecodes.BTN_DPAD_DOWN,
        'dpad_left': ecodes.BTN_DPAD_LEFT,
        'dpad_right': ecodes.BTN_DPAD_RIGHT,

        # Axes
        'left_x': ecodes.ABS_X,
        'left_y': ecodes.ABS_Y,
        'right_x': ecodes.ABS_RX,
        'right_y': ecodes.ABS_RY,
        'lt': ecodes.ABS_Z,
        'rt': ecodes.ABS_RZ,
    }

    def __init__(self, config_path: Optional[str] = None):
        """Initialize mapper with configuration."""
        self.mappings = self.DEFAULT_MAPPINGS.copy()
        self.active_axes = {}  # Track active axis states

        if config_path and os.path.exists(config_path):
            self.load_config(config_path)

    def load_config(self, config_path: str):
        """Load key mappings from YAML configuration file."""
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)

            if 'mappings' in config:
                # Validate and merge custom mappings
                for key, mapping in config['mappings'].items():
                    if self._validate_mapping(mapping):
                        self.mappings[key] = mapping

            print(f"Loaded configuration from {config_path}")
        except Exception as e:
            print(f"Error loading configuration: {e}")

    def _validate_mapping(self, mapping: Dict) -> bool:
        """Validate a mapping configuration."""
        if 'type' not in mapping or 'control' not in mapping:
            return False

        if mapping['type'] not in ['button', 'axis', 'trigger']:
            return False

        if mapping['control'] not in self.CONTROL_MAP:
            return False

        if mapping['type'] in ['axis', 'trigger'] and 'value' not in mapping:
            return False

        return True

    def get_mapping(self, key: str) -> Optional[Dict[str, Any]]:
        """Get the mapping for a keyboard key."""
        return self.mappings.get(key)

    def map_key_to_gamepad(self, key: str) -> Optional[Tuple[str, int, Optional[int]]]:
        """
        Map a keyboard key to gamepad control.

        Returns:
            Tuple of (type, code, value) or None if no mapping exists
        """
        mapping = self.get_mapping(key)
        if not mapping:
            return None

        control_code = self.CONTROL_MAP.get(mapping['control'])
        if control_code is None:
            return None

        value = mapping.get('value', None)
        return (mapping['type'], control_code, value)

    def handle_axis_release(self, key: str) -> Optional[Tuple[str, int, int]]:
        """
        Handle axis release (return to neutral).

        Returns:
            Tuple of (type, code, neutral_value) or None
        """
        mapping = self.get_mapping(key)
        if not mapping or mapping['type'] not in ['axis', 'trigger']:
            return None

        control_code = self.CONTROL_MAP.get(mapping['control'])
        if control_code is None:
            return None

        # Return to neutral position (0 for axes, 0 for triggers)
        return ('axis', control_code, 0)

    def save_config(self, config_path: str):
        """Save current mappings to YAML configuration file."""
        config = {
            'mappings': self.mappings,
            'description': 'Virtual Gamepad key mappings configuration'
        }

        try:
            with open(config_path, 'w') as f:
                yaml.dump(config, f, default_flow_style=False, sort_keys=False)
            print(f"Configuration saved to {config_path}")
        except Exception as e:
            print(f"Error saving configuration: {e}")