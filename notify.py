"""Terminal ya Python script se direct Sakura ko reaction bhejne ke liye helper.

Usage:
    python notify.py ok "Code run ho gaya!"
    python notify.py err "SyntaxError aa gaya!"
"""

import json
import sys
import time
from config import EVENT_FILE


def send_event(kind: str, message: str = ""):
    payload = {"kind": kind, "message": message, "ts": time.time()}
    with open(EVENT_FILE, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python notify.py <ok|err|tea|read|bow|pat> [message]")
        sys.exit(1)
    send_event(sys.argv[1].lower(), " ".join(sys.argv[2:]) if len(sys.argv) > 2 else "")
