"""Laptop battery, charging, late-night mood & stretch reminder helper."""

import datetime
import sys


def get_battery_status():
    """Returns dict {'percent': int|None, 'charging': bool|None} on Windows."""
    if not sys.platform.startswith("win"):
        return {"percent": None, "charging": None}

    try:
        import ctypes
        from ctypes import wintypes

        class SYSTEM_POWER_STATUS(ctypes.Structure):
            _fields_ = [
                ("ACLineStatus", wintypes.BYTE),
                ("BatteryFlag", wintypes.BYTE),
                ("BatteryLifePercent", wintypes.BYTE),
                ("SystemStatusFlag", wintypes.BYTE),
                ("BatteryLifeTime", wintypes.DWORD),
                ("BatteryFullLifeTime", wintypes.DWORD),
            ]

        status = SYSTEM_POWER_STATUS()
        if ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(status)):
            pct = int(status.BatteryLifePercent)
            if pct == 255 or status.BatteryFlag == 128:
                return {"percent": None, "charging": None}  # Desktop PC (no battery)
            charging = (status.ACLineStatus == 1)
            return {"percent": pct, "charging": charging}
    except Exception:
        pass
    return {"percent": None, "charging": None}


def is_late_night(start_hour=23, end_hour=5):
    hour = datetime.datetime.now().hour
    if start_hour > end_hour:
        return hour >= start_hour or hour < end_hour
    return start_hour <= hour < end_hour
