#!/usr/bin/env python3
"""Keyboard input capture and handling using python-xlib."""

import logging
from typing import Callable, Dict, Optional, Set
from Xlib import X, XK, display
from Xlib.ext import record
from Xlib.protocol import rq
import threading
import signal


class KeyboardListener:
    """Captures keyboard events using X11."""

    def __init__(self, on_press: Optional[Callable] = None, on_release: Optional[Callable] = None):
        """Initialize keyboard listener with callbacks."""
        self.on_press = on_press
        self.on_release = on_release
        self.display_local = display.Display()
        self.display_record = display.Display()
        self.context = None
        self._running = False
        self._thread = None
        self._pressed_keys: Set[int] = set()
        self.logger = logging.getLogger(__name__)

        # Map of keysyms to readable names
        self.key_names = {
            XK.XK_w: 'w', XK.XK_a: 'a', XK.XK_s: 's', XK.XK_d: 'd',
            XK.XK_W: 'W', XK.XK_A: 'A', XK.XK_S: 'S', XK.XK_D: 'D',
            XK.XK_t: 't', XK.XK_T: 'T',
            XK.XK_Up: 'up', XK.XK_Down: 'down', XK.XK_Left: 'left', XK.XK_Right: 'right',
            XK.XK_space: 'space', XK.XK_Return: 'enter',
            XK.XK_Shift_L: 'shift_l', XK.XK_Shift_R: 'shift_r',
            XK.XK_Control_L: 'ctrl_l', XK.XK_Control_R: 'ctrl_r',
            XK.XK_Tab: 'tab', XK.XK_Escape: 'escape',
            XK.XK_q: 'q', XK.XK_e: 'e', XK.XK_r: 'r', XK.XK_f: 'f',
            XK.XK_Q: 'Q', XK.XK_E: 'E', XK.XK_R: 'R', XK.XK_F: 'F',
            XK.XK_h: 'h', XK.XK_H: 'H', XK.XK_o: 'o', XK.XK_O: 'O',
            XK.XK_y: 'y', XK.XK_Y: 'Y', XK.XK_u: 'u', XK.XK_U: 'U',
            XK.XK_l: 'l', XK.XK_L: 'L', XK.XK_c: 'c', XK.XK_C: 'C',
            XK.XK_n: 'n', XK.XK_N: 'N', XK.XK_g: 'g', XK.XK_G: 'G',
            XK.XK_v: 'v', XK.XK_V: 'V', XK.XK_z: 'z', XK.XK_Z: 'Z',
            XK.XK_x: 'x', XK.XK_X: 'X',
            XK.XK_1: '1', XK.XK_2: '2', XK.XK_3: '3', XK.XK_4: '4',
            XK.XK_i: 'i', XK.XK_j: 'j', XK.XK_k: 'k',
            XK.XK_I: 'I', XK.XK_J: 'J', XK.XK_K: 'K', XK.XK_L: 'L',
            XK.XK_Home: 'home', XK.XK_End: 'end',
            XK.XK_bracketleft: '[', XK.XK_bracketright: ']',
            XK.XK_braceleft: '{', XK.XK_braceright: '}',
            XK.XK_parenleft: '(', XK.XK_parenright: ')',
            XK.XK_slash: '/', XK.XK_backslash: '\\',
            XK.XK_semicolon: ';', XK.XK_colon: ':',
            XK.XK_apostrophe: "'", XK.XK_quotedbl: '"',
            XK.XK_comma: ',', XK.XK_period: '.',
            XK.XK_minus: '-', XK.XK_equal: '=',
            XK.XK_grave: '`', XK.XK_asciitilde: '~',
        }

    def _process_event(self, reply):
        """Process X11 events."""
        data = reply.data
        while len(data):
            event, data = rq.EventField(None).parse_binary_value(
                data, self.display_record.display, None, None
            )

            if event.type == X.KeyPress:
                keycode = event.detail
                keysym = self.display_local.keycode_to_keysym(keycode, 0)
                key_name = self.key_names.get(keysym, f"key_{keycode}")
                self.logger.debug(f"Key pressed - name: {key_name}, keycode: {keycode}, keysym: {keysym}")

                if keycode not in self._pressed_keys:
                    self._pressed_keys.add(keycode)
                    if self.on_press:
                        self.logger.debug(f"Calling on_press callback for {key_name}")
                        self.on_press(key_name, keycode, keysym)

            elif event.type == X.KeyRelease:
                keycode = event.detail
                keysym = self.display_local.keycode_to_keysym(keycode, 0)
                key_name = self.key_names.get(keysym, f"key_{keycode}")

                if keycode in self._pressed_keys:
                    self._pressed_keys.remove(keycode)
                    if self.on_release:
                        self.on_release(key_name, keycode, keysym)

    def _record_callback(self, reply):
        """Callback for X11 record extension."""
        if reply.category != record.FromServer:
            return
        if reply.client_swapped:
            return
        if not len(reply.data) or reply.data[0] < 2:
            return

        self._process_event(reply)

    def start(self):
        """Start listening for keyboard events."""
        if self._running:
            return

        self._running = True

        # Create recording context
        self.context = self.display_record.record_create_context(
            0,
            [record.AllClients],
            [{
                'core_requests': (0, 0),
                'core_replies': (0, 0),
                'ext_requests': (0, 0, 0, 0),
                'ext_replies': (0, 0, 0, 0),
                'delivered_events': (0, 0),
                'device_events': (X.KeyPressMask, X.KeyReleaseMask),
                'errors': (0, 0),
                'client_started': False,
                'client_died': False,
            }]
        )

        # Start recording in a separate thread
        self._thread = threading.Thread(target=self._run_record)
        self._thread.daemon = True
        self._thread.start()
        self.logger.info("Keyboard listener started")

    def _run_record(self):
        """Run the record loop."""
        try:
            # Ensure display is synchronized before starting
            self.display_record.sync()
            self.display_record.record_enable_context(
                self.context,
                self._record_callback
            )
            self.display_record.record_free_context(self.context)
        except AttributeError as e:
            if "BadRRModeError" in str(e):
                self.logger.warning("X11 RECORD extension error - this might be a Wayland session")
                self.logger.warning("Try running with X11: GDK_BACKEND=x11 or use a different input method")
            else:
                self.logger.error(f"Record loop error: {e}")
                import traceback
                self.logger.error(traceback.format_exc())
        except Exception as e:
            self.logger.error(f"Record loop error: {e}")
            self.logger.error(f"Error type: {type(e).__name__}")
            import traceback
            self.logger.error(traceback.format_exc())
        finally:
            self._running = False

    def stop(self):
        """Stop listening for keyboard events."""
        if not self._running:
            return

        self._running = False

        # Disable record context
        if self.context:
            try:
                self.display_local.record_disable_context(self.context)
                self.display_local.record_free_context(self.context)
                self.display_local.flush()
            except:
                pass

        # Wait for thread to finish
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)

        self._pressed_keys.clear()
        self.logger.info("Keyboard listener stopped")

    def is_pressed(self, keycode: int) -> bool:
        """Check if a key is currently pressed."""
        return keycode in self._pressed_keys