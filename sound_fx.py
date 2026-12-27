"""Soft wind-chime sound effects player (built-in winsound, zero extra pip package)."""

import os
import sys


class SoundPlayer:
    def __init__(self, sound_dir, enabled=True):
        self.sound_dir = sound_dir
        self.enabled = enabled

    def toggle(self):
        self.enabled = not self.enabled
        return self.enabled

    def play(self, name):
        if not self.enabled or not sys.platform.startswith("win"):
            return
        path = os.path.join(self.sound_dir, f"{name}.wav")
        if not os.path.exists(path):
            return
        try:
            import winsound
            winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
        except Exception:
            pass
