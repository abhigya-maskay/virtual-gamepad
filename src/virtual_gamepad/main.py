#!/usr/bin/env python3
"""Main entry point for the virtual gamepad emulator."""

import sys
import os
import signal
import time
import argparse
import logging
from typing import Optional, Dict, Set

from .gamepad import VirtualGamepad
from .mapper import KeyMapper


class VirtualGamepadController:
    """Main controller that connects keyboard input to virtual gamepad."""

    def __init__(self, config_path: Optional[str] = None, verbose: bool = False, enable_footpedal: bool = True, enable_joystick: bool = True):
        """Initialize the virtual gamepad controller."""
        # Setup logging
        log_level = logging.DEBUG if verbose else logging.INFO
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        self.logger = logging.getLogger(__name__)

        self.gamepad = VirtualGamepad()
        self.mapper = KeyMapper(config_path)
        self.keyboard = None
        self.footpedal = None
        self.joystick = None
        self.enable_footpedal = enable_footpedal
        self.enable_joystick = enable_joystick
        self._running = False

        # Track active axis keys for proper neutral return
        self.active_axis_keys: Dict[int, Set[str]] = {
            # Track which keys are affecting each axis
        }

        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def _signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        self.logger.info("Received shutdown signal")
        self.stop()
        sys.exit(0)

    def on_key_press(self, key: str, keycode: int, keysym: int):
        """Handle key press events."""
        self.logger.debug(f"Key press received: '{key}' (keycode={keycode}, keysym={keysym})")
        mapping_result = self.mapper.map_key_to_gamepad(key)
        if not mapping_result:
            self.logger.debug(f"No mapping found for key '{key}'")
            return

        input_type, control_code, value = mapping_result
        self.logger.debug(f"Mapped '{key}' to {input_type} {control_code} with value {value}")

        if input_type == 'button':
            self.gamepad.press_button(control_code)
            self.logger.info(f"Pressed button: {key} -> {control_code}")

            # For D-pad buttons, also send HAT axis events for Steam compatibility
            from evdev import ecodes
            if control_code == ecodes.BTN_DPAD_LEFT:
                self.gamepad.set_axis(ecodes.ABS_HAT0X, -1)
            elif control_code == ecodes.BTN_DPAD_RIGHT:
                self.gamepad.set_axis(ecodes.ABS_HAT0X, 1)
            elif control_code == ecodes.BTN_DPAD_UP:
                self.gamepad.set_axis(ecodes.ABS_HAT0Y, -1)
            elif control_code == ecodes.BTN_DPAD_DOWN:
                self.gamepad.set_axis(ecodes.ABS_HAT0Y, 1)

        elif input_type in ['axis', 'trigger']:
            self.gamepad.set_axis(control_code, value)
            self.logger.info(f"Set axis: {key} -> {control_code} = {value}")

            # Track which key is affecting this axis
            if control_code not in self.active_axis_keys:
                self.active_axis_keys[control_code] = set()
            self.active_axis_keys[control_code].add(key)

    def on_key_release(self, key: str, keycode: int, keysym: int):
        """Handle key release events."""
        self.logger.debug(f"Key release received: '{key}' (keycode={keycode}, keysym={keysym})")
        mapping_result = self.mapper.map_key_to_gamepad(key)
        if not mapping_result:
            self.logger.debug(f"No mapping found for key '{key}'")
            return

        input_type, control_code, _ = mapping_result

        if input_type == 'button':
            self.gamepad.release_button(control_code)
            self.logger.info(f"Released button: {key} -> {control_code}")

            # For D-pad buttons, also reset HAT axis events for Steam compatibility
            from evdev import ecodes
            if control_code == ecodes.BTN_DPAD_LEFT or control_code == ecodes.BTN_DPAD_RIGHT:
                self.gamepad.set_axis(ecodes.ABS_HAT0X, 0)
            elif control_code == ecodes.BTN_DPAD_UP or control_code == ecodes.BTN_DPAD_DOWN:
                self.gamepad.set_axis(ecodes.ABS_HAT0Y, 0)

        elif input_type in ['axis', 'trigger']:
            # Remove this key from active axis keys
            if control_code in self.active_axis_keys:
                self.active_axis_keys[control_code].discard(key)

                # If no more keys are affecting this axis, return to neutral
                if not self.active_axis_keys[control_code]:
                    self.gamepad.set_axis(control_code, 0)
                    self.logger.info(f"Reset axis: {key} -> {control_code} = 0")
                    del self.active_axis_keys[control_code]

    def start(self):
        """Start the virtual gamepad controller."""
        self.logger.info("Starting Virtual Gamepad Controller")

        # Create virtual gamepad device
        if not self.gamepad.create():
            self.logger.error("Failed to create virtual gamepad device")
            self.logger.error("Make sure you have permission to access /dev/uinput")
            self.logger.error("You may need to run: sudo modprobe uinput")
            self.logger.error("Or add your user to the 'input' group")
            return False

        # Detect session type and choose appropriate keyboard listener
        session_type = os.environ.get('XDG_SESSION_TYPE', '').lower()

        if session_type == 'x11':
            self.logger.info("Detected X11 session - using X11 keyboard listener")
            from .keyboard import KeyboardListener
            self.keyboard = KeyboardListener(
                on_press=self.on_key_press,
                on_release=self.on_key_release
            )
        else:
            # Use evdev for Wayland, TTY, or any non-X11 session
            self.logger.info(f"Session type '{session_type}' - using evdev keyboard listener")
            try:
                from .keyboard_evdev import KeyboardListenerEvdev
                self.keyboard = KeyboardListenerEvdev(
                    on_press=self.on_key_press,
                    on_release=self.on_key_release
                )
            except ImportError:
                self.logger.warning("Could not import evdev keyboard listener, falling back to X11")
                from .keyboard import KeyboardListener
                self.keyboard = KeyboardListener(
                    on_press=self.on_key_press,
                    on_release=self.on_key_release
                )

        # Start listening
        self.keyboard.start()

        # Start foot pedal listener if enabled
        if self.enable_footpedal:
            try:
                from .footpedal import FootPedalListener
                self.footpedal = FootPedalListener(
                    on_press=self.on_key_press,
                    on_release=self.on_key_release
                )
                if self.footpedal.start():
                    self.logger.info("Foot pedal listener enabled")
                else:
                    self.logger.warning("Failed to start foot pedal listener (device may not be connected)")
                    self.footpedal = None
            except Exception as e:
                self.logger.warning(f"Could not initialize foot pedal listener: {e}")
                self.footpedal = None

        # Start joystick listener if enabled
        if self.enable_joystick:
            try:
                from .joystick import JoystickListener
                # EXTREME sensitivity (15.0) = tiny movements go to full deflection, virtually no dead zone
                self.joystick = JoystickListener(self.gamepad, sensitivity=15.0)
                if self.joystick.start():
                    self.logger.info("Joystick listener enabled (controls left analog stick, extreme sensitivity)")
                else:
                    self.logger.warning("Failed to start joystick listener (device may not be connected)")
                    self.joystick = None
            except Exception as e:
                self.logger.warning(f"Could not initialize joystick listener: {e}")
                self.joystick = None

        self._running = True

        self.logger.info("Virtual gamepad is active. Press Ctrl+C to stop.")
        self.logger.info("Key mappings:")

        # Group mappings by control type for display
        movement_keys = {'forward': None, 'backward': None, 'left': None, 'right': None}
        camera_keys = {'up': None, 'down': None, 'left': None, 'right': None}
        button_keys = {}
        trigger_keys = {}
        dpad_keys = []

        for key, mapping in self.mapper.mappings.items():
            control = mapping['control']
            display_key = key.upper() if len(key) == 1 else key.title()

            if control in ['left_x', 'left_y']:
                if control == 'left_y' and mapping['value'] < 0:
                    movement_keys['forward'] = display_key
                elif control == 'left_y' and mapping['value'] > 0:
                    movement_keys['backward'] = display_key
                elif control == 'left_x' and mapping['value'] < 0:
                    movement_keys['left'] = display_key
                elif control == 'left_x' and mapping['value'] > 0:
                    movement_keys['right'] = display_key

            elif control in ['right_x', 'right_y']:
                if control == 'right_y' and mapping['value'] < 0:
                    camera_keys['up'] = display_key
                elif control == 'right_y' and mapping['value'] > 0:
                    camera_keys['down'] = display_key
                elif control == 'right_x' and mapping['value'] < 0:
                    camera_keys['left'] = display_key
                elif control == 'right_x' and mapping['value'] > 0:
                    camera_keys['right'] = display_key

            elif mapping['type'] == 'button':
                if control.startswith('dpad_'):
                    dpad_keys.append(display_key)
                else:
                    button_keys[control] = display_key

            elif mapping['type'] == 'trigger':
                trigger_keys[control] = display_key

        # Display grouped mappings
        if any(movement_keys.values()):
            m_str = ''.join([
                movement_keys['forward'] or '?',
                movement_keys['backward'] or '?',
                movement_keys['left'] or '?',
                movement_keys['right'] or '?'
            ])
            self.logger.info(f"  {m_str}: Left stick movement (forward/back/left/right)")

        if any(camera_keys.values()):
            c_str = '/'.join([
                camera_keys['up'] or '?',
                camera_keys['down'] or '?',
                camera_keys['left'] or '?',
                camera_keys['right'] or '?'
            ])
            self.logger.info(f"  {c_str}: Right stick camera (up/down/left/right)")

        if 'a' in button_keys:
            self.logger.info(f"  {button_keys['a']}: A button")
        if 'b' in button_keys:
            self.logger.info(f"  {button_keys['b']}: B button")
        if 'x' in button_keys:
            self.logger.info(f"  {button_keys['x']}: X button")
        if 'y' in button_keys:
            self.logger.info(f"  {button_keys['y']}: Y button")
        if 'lb' in button_keys or 'rb' in button_keys:
            lb = button_keys.get('lb', '?')
            rb = button_keys.get('rb', '?')
            self.logger.info(f"  {lb}/{rb}: Shoulder buttons")
        if trigger_keys:
            triggers = [f"{key}: {control.upper()}" for control, key in trigger_keys.items()]
            self.logger.info(f"  {', '.join(triggers)}")
        if dpad_keys:
            self.logger.info(f"  Arrow keys: D-pad")

        # Keep running
        try:
            while self._running:
                time.sleep(0.1)
        except KeyboardInterrupt:
            pass

        self.stop()
        return True

    def stop(self):
        """Stop the virtual gamepad controller."""
        if not self._running:
            return

        self._running = False
        self.logger.info("Stopping Virtual Gamepad Controller")

        # Stop keyboard listener
        if self.keyboard:
            self.keyboard.stop()

        # Stop foot pedal listener
        if self.footpedal:
            self.footpedal.stop()

        # Stop joystick listener
        if self.joystick:
            self.joystick.stop()

        # Reset and close gamepad
        if self.gamepad:
            self.gamepad.reset_axes()
            self.gamepad.close()

        self.logger.info("Virtual Gamepad Controller stopped")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Virtual Gamepad - Emulate a gamepad using keyboard input"
    )
    parser.add_argument(
        "-c", "--config",
        help="Path to configuration file (default: config.yaml)",
        default="config.yaml"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )
    parser.add_argument(
        "--no-footpedal",
        action="store_true",
        help="Disable foot pedal input"
    )
    parser.add_argument(
        "--no-joystick",
        action="store_true",
        help="Disable joystick/flight stick input"
    )
    parser.add_argument(
        "--save-default-config",
        help="Save default configuration to specified file",
        metavar="PATH"
    )

    args = parser.parse_args()

    # Save default config if requested
    if args.save_default_config:
        mapper = KeyMapper()
        mapper.save_config(args.save_default_config)
        print(f"Default configuration saved to {args.save_default_config}")
        return 0

    # Check if running as root (not recommended but sometimes needed)
    if os.geteuid() == 0:
        print("Warning: Running as root. Consider adding your user to the 'input' group instead.")

    # Start the controller
    controller = VirtualGamepadController(
        config_path=args.config,
        verbose=args.verbose,
        enable_footpedal=not args.no_footpedal,
        enable_joystick=not args.no_joystick
    )

    if controller.start():
        return 0
    else:
        return 1


if __name__ == "__main__":
    sys.exit(main())