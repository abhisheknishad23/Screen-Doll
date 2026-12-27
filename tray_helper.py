"""Optional real Windows System Tray icon (works automatically if pystray is installed)."""

import os
import threading


def start_system_tray(icon_path, on_toggle_visible, on_toggle_mute, on_pomodoro, on_todo, on_exit):
    """Returns pystray Icon object if available, otherwise None (graceful fallback)."""
    try:
        import pystray
        from PIL import Image
    except ImportError:
        return None

    if not os.path.exists(icon_path):
        return None

    img = Image.open(icon_path)
    menu = pystray.Menu(
        pystray.MenuItem("Show / Hide Sakura", lambda icon, item: on_toggle_visible(), default=True),
        pystray.MenuItem("Mute / Unmute Sound", lambda icon, item: on_toggle_mute()),
        pystray.MenuItem("Start 25m Pomodoro", lambda icon, item: on_pomodoro()),
        pystray.MenuItem("Mini To-Do List", lambda icon, item: on_todo()),
        pystray.MenuItem("Exit", lambda icon, item: on_exit()),
    )
    tray_icon = pystray.Icon("SakuraDoll", img, "Sakura Desktop Doll", menu)
    t = threading.Thread(target=tray_icon.run, daemon=True)
    t.start()
    return tray_icon
