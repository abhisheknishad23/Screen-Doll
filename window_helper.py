"""Open app windows, desktop-icon visibility & single-instance mutex (Windows ctypes)."""

import sys

_MUTEX_HANDLE = None


def acquire_single_instance_lock(name="Global\\SakuraPixarDollSingleInstance"):
    """Prevents duplicate dolls from opening on double-click."""
    if not sys.platform.startswith("win"):
        return True
    global _MUTEX_HANDLE
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.CreateMutexW(None, False, name)
        last_err = kernel32.GetLastError()
        ERROR_ALREADY_EXISTS = 183
        if last_err == ERROR_ALREADY_EXISTS:
            return False
        _MUTEX_HANDLE = handle
        return True
    except Exception:
        return True


def are_desktop_icons_visible():
    if not sys.platform.startswith("win"):
        return True

    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    found_listview = None

    def check_parent(parent_hwnd):
        defview = user32.FindWindowExW(parent_hwnd, 0, "SHELLDLL_DefView", None)
        if defview:
            lv = user32.FindWindowExW(defview, 0, "SysListView32", "FolderView")
            if not lv:
                lv = user32.FindWindowExW(defview, 0, "SysListView32", None)
            if lv:
                return lv
        return None

    progman = user32.FindWindowW("Progman", None)
    if progman:
        found_listview = check_parent(progman)

    if not found_listview:
        WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

        def enum_worker(hwnd, lparam):
            nonlocal found_listview
            cls_buf = ctypes.create_unicode_buffer(64)
            user32.GetClassNameW(hwnd, cls_buf, 64)
            if cls_buf.value == "WorkerW":
                lv = check_parent(hwnd)
                if lv:
                    found_listview = lv
                    return False
            return True

        user32.EnumWindows(WNDENUMPROC(enum_worker), 0)

    if not found_listview:
        return True
    return bool(user32.IsWindowVisible(found_listview))


def get_open_app_windows(exclude_hwnd=None, screen_w=1920, screen_h=1080):
    if not sys.platform.startswith("win"):
        return []

    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    windows = []

    class RECT(ctypes.Structure):
        _fields_ = [
            ("left", wintypes.LONG),
            ("top", wintypes.LONG),
            ("right", wintypes.LONG),
            ("bottom", wintypes.LONG),
        ]

    ignored_classes = {
        "Shell_TrayWnd", "Shell_SecondaryTrayWnd", "Progman", "WorkerW",
        "Windows.UI.Core.CoreWindow", "DV2ControlHost",
    }

    WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    def enum_cb(hwnd, lparam):
        if hwnd == exclude_hwnd or not user32.IsWindowVisible(hwnd) or user32.IsIconic(hwnd):
            return True
        length = user32.GetWindowTextLengthW(hwnd)
        if length == 0:
            return True
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value.strip()
        if not title or title == "Sakura Pixar Doll":
            return True

        cls_buf = ctypes.create_unicode_buffer(256)
        user32.GetClassNameW(hwnd, cls_buf, 256)
        if cls_buf.value in ignored_classes:
            return True

        rect = RECT()
        if not user32.GetWindowRect(hwnd, ctypes.byref(rect)):
            return True
        if (rect.right - rect.left) < 140 or (rect.bottom - rect.top) < 80 or rect.top <= 4:
            return True
        if rect.right <= 0 or rect.left >= screen_w or rect.top >= screen_h - 60:
            return True

        windows.append({"hwnd": hwnd, "title": title, "left": rect.left, "top": rect.top, "right": rect.right, "bottom": rect.bottom})
        return True

    user32.EnumWindows(WNDENUMPROC(enum_cb), 0)
    return windows
