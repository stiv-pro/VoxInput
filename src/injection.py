import logging
import os
import subprocess

from pynput.keyboard import Controller, Key

logger = logging.getLogger(__name__)

class TextInjector:
    def __init__(self):
        self.keyboard = Controller()
        self.session_type = os.environ.get('XDG_SESSION_TYPE', 'x11').lower()
        logger.info(f"Session type detected: {self.session_type}")

    def type_text(self, text):
        """
        Types the text at the current cursor position.
        Adds a space at the end for continuity.
        Uses different strategies based on display server (Wayland vs X11).
        """
        # Clean text if needed
        text = text.strip()
        if not text:
            return

        full_text = text + ' '
        logger.info(f"Injecting text: '{full_text}'")

        # On Wayland, pynput works natively and handles Unicode correctly
        if self.session_type == 'wayland':
            try:
                logger.info("Using pynput (native Wayland)")
                self.keyboard.type(full_text)
                return
            except Exception as e:
                logger.error(f"pynput injection failed on Wayland: {e}")
                return

        # On X11, try clipboard method for better Unicode support
        try:
            # Use wl-copy (Wayland) or xclip (X11) for clipboard
            if self.session_type == 'wayland':
                clip_cmd = ['wl-copy']
                paste_cmd = ['wl-paste']
                method = 'wl-clipboard'
            else:
                clip_cmd = ['xclip', '-selection', 'clipboard']
                paste_cmd = ['xdotool', 'key', '--clearmodifiers', 'ctrl+v']
                method = 'xdotool + clipboard'

            logger.info(f"Using {method}")

            # Copy to clipboard
            clip_process = subprocess.Popen(clip_cmd, stdin=subprocess.PIPE)
            clip_process.communicate(input=full_text.encode('utf-8'))

            if clip_process.returncode == 0:
                # Paste from clipboard
                subprocess.run(paste_cmd, check=True)
                logger.info(f"Text injected successfully via {method}")
                return
        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            logger.warning(f"Clipboard method failed: {e}, falling back to pynput")

        # Final fallback to pynput (works on both X11 and Wayland)
        try:
            logger.info("Using pynput (fallback)")
            self.keyboard.type(full_text)
            logger.info("Text injected successfully via pynput")
        except Exception as e:
             logger.error(f"Text injection failed: {e}")

    def backspace(self):
        try:
            subprocess.run(['xdotool', 'key', 'BackSpace'], check=True)
            return
        except Exception:
            pass

        self.keyboard.press(Key.backspace)
        self.keyboard.release(Key.backspace)
