"""Sakura Pixar 3D Desktop Doll v7 settings (Outfit / Season Switcher + PyInstaller ready!)."""

import os
import sys

if getattr(sys, "frozen", False):
    BASE_DIR = sys._MEIPASS
    DATA_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DATA_DIR = BASE_DIR

GIF_DIR = os.path.join(BASE_DIR, "assets", "gifs")
SOUND_DIR = os.path.join(BASE_DIR, "assets", "sounds")
TRAY_ICON_PATH = os.path.join(BASE_DIR, "assets", "tray_icon.png")

EVENT_FILE = os.path.join(DATA_DIR, ".sakura_event.json")
TODO_FILE = os.path.join(DATA_DIR, "todos.json")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")

OUTFITS = {
    "pink_sakura": "Pink Sakura Kimono 🌸",
    "night_yukata": "Night Indigo Yukata 🌙",
    "winter_sweater": "Winter Sweater ❄️",
}
DEFAULT_OUTFIT = "pink_sakura"

DOLL_SIZE = (250, 250)
TASKBAR_MARGIN = 18

WALK_SPEED = 2
GRAVITY_ENABLED = True
GRAVITY_STEP = 28

CRY_FALL_DISTANCE = 140
CRY_DURATION_MS = 4200
BOW_DURATION_MS = 3000
DANCE_DURATION_MS = 5000
REACT_DURATION_MS = 4500
PAT_DURATION_MS = 2800

POMODORO_FOCUS_MIN = 25
POMODORO_BREAK_MIN = 5
STRETCH_REMINDER_MIN = 45
LOW_BATTERY_PCT = 20
LATE_NIGHT_START_HOUR = 23
LATE_NIGHT_END_HOUR = 5

SIT_ON_WINDOWS = True
CLIPBOARD_CODING_WATCH = True
DROP_IF_ICONS_HIDDEN = True
SOUND_ENABLED_DEFAULT = True
BATTERY_WATCH_ENABLED = True
SINGLE_INSTANCE_ENABLED = True

CHROMA_HEX = "#ff00ff"
CHROMA_RGB = (255, 0, 255)

SLEEP_DURATION_RANGE = (8000, 14000)
ACTIVE_DURATION_RANGE = (5500, 10000)
