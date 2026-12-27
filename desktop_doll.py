"""Sakura Pixar 3D Desktop Doll v7
Productivity (Pomodoro, Mini To-Do, Coding Reactions) + Smart Laptop Reactions (Battery, Night Mood, Stretch, Single-Instance)
+ Aesthetic Fun (Head-Pat Blush, Wind-Chime Sound FX, Hide/Show + System Tray)!
"""

import json
import os
import sys
import time
import random
import tkinter as tk
from tkinter import messagebox

from config import (
    GIF_DIR,
    SOUND_DIR,
    TRAY_ICON_PATH,
    EVENT_FILE,
    TODO_FILE,
    SETTINGS_FILE,
    OUTFITS,
    DEFAULT_OUTFIT,
    DOLL_SIZE,
    TASKBAR_MARGIN,
    WALK_SPEED,
    GRAVITY_ENABLED,
    GRAVITY_STEP,
    CRY_FALL_DISTANCE,
    CRY_DURATION_MS,
    BOW_DURATION_MS,
    DANCE_DURATION_MS,
    REACT_DURATION_MS,
    PAT_DURATION_MS,
    POMODORO_FOCUS_MIN,
    POMODORO_BREAK_MIN,
    STRETCH_REMINDER_MIN,
    LOW_BATTERY_PCT,
    LATE_NIGHT_START_HOUR,
    LATE_NIGHT_END_HOUR,
    SIT_ON_WINDOWS,
    CLIPBOARD_CODING_WATCH,
    DROP_IF_ICONS_HIDDEN,
    SOUND_ENABLED_DEFAULT,
    BATTERY_WATCH_ENABLED,
    SINGLE_INSTANCE_ENABLED,
    CHROMA_HEX,
    CHROMA_RGB,
    SLEEP_DURATION_RANGE,
    ACTIVE_DURATION_RANGE,
)
from gif_loader import load_gif_frames
from sound_fx import SoundPlayer
from system_monitor import get_battery_status, is_late_night
from window_helper import get_open_app_windows, are_desktop_icons_visible, acquire_single_instance_lock
from coding_watcher import classify_clipboard_text
from todo_manager import MiniTodoWindow
from tray_helper import start_system_tray


AESTHETIC_WHISPERS = [
    "Tea break jii?",
    "Shanti se focus kariye",
    "Thoda Baat vat kar lijiye 🌿",
    "Aaram se Code kariye 🌸",
    "Thoda paani pi lo jii 💧",
]
ERROR_MESSAGES = [
    "Oops! Error aa gaya Fix kar dete hain!",
    "Bug mila hai ji — ek baar line check karo",
    "Chinta mat kariye, solve ho jayegi",
]
SUCCESS_MESSAGES = [
    "Yay! Code run ho gaya! ✨",
    "Clean run — 0 errors! 🎉",
    "Bahut badhiya! 💖",
]


class SakuraPixarDollV7:
    def __init__(self):
        if SINGLE_INSTANCE_ENABLED and not acquire_single_instance_lock():
            root_tmp = tk.Tk()
            root_tmp.withdraw()
            messagebox.showinfo("Sakura Doll", "Sakura pehle se aapki screen par chal rahi hai 🌸")
            root_tmp.destroy()
            return

        self.root = tk.Tk()
        self.root.title("Sakura Pixar Doll")
        self.root.overrideredirect(True)
        self.root.wm_attributes("-topmost", True)

        if sys.platform.startswith("win"):
            self.root.config(bg=CHROMA_HEX)
            self.root.wm_attributes("-transparentcolor", CHROMA_HEX)
            self.label_bg = CHROMA_HEX
        elif sys.platform == "darwin":
            self.root.config(bg="systemTransparent")
            self.root.wm_attributes("-transparent", True)
            self.label_bg = "systemTransparent"
        else:
            self.root.config(bg=CHROMA_HEX)
            self.label_bg = CHROMA_HEX

        self.screen_w = self.root.winfo_screenwidth()
        self.screen_h = self.root.winfo_screenheight()
        self.ground_y = self.screen_h - DOLL_SIZE[1] - TASKBAR_MARGIN

        self.x = self.screen_w - DOLL_SIZE[0] - 100
        self.y = self.ground_y
        self.root.geometry(f"{DOLL_SIZE[0]}x{DOLL_SIZE[1]}+{self.x}+{self.y}")
        self.root.update_idletasks()
        self.hwnd = self.root.winfo_id()

        self.sound = SoundPlayer(SOUND_DIR, enabled=SOUND_ENABLED_DEFAULT)
        self.todo = MiniTodoWindow(self.root, TODO_FILE, on_complete_cb=self._on_todo_completed)
        self.current_outfit = self._load_saved_outfit()
        self.animations = self._load_all_animations(self.current_outfit)

        self.label = tk.Label(self.root, bg=self.label_bg, bd=0, highlightthickness=0)
        self.label.pack()

        # Floating speech bubble + Pomodoro badge + hidden dock dot
        self.bubble = None
        self.bubble_timer = None
        self.pomo_badge = None
        self.hidden_dot = None
        self.visible = True

        # State tracking
        self.state = "idle"
        self.frame_index = 0
        self.dragging = False
        self.falling = False
        self.pinned_on_icon = False
        self.fall_start_y = self.y
        self.perched_hwnd = None
        self.perch_left = 0
        self.perch_right = self.screen_w
        self.action_timer = None
        self.drag_offset_x = 0
        self.drag_offset_y = 0

        # Head-pat hover detector
        self._last_hover_x = None
        self._pat_score = 0
        self._last_pat_time = 0.0

        # Pomodoro state
        self.pomo_remaining_sec = 0
        self.pomo_mode = None  # 'focus' or 'break'
        self.pomo_job = None

        # Smart laptop-aware state
        self.last_clipboard = self._safe_clipboard()
        self.last_event_ts = 0.0
        self.low_battery_warned = False
        self.last_charging_state = None
        self.late_night_greeted = False
        self.last_stretch_ts = time.time()

        # Build right-click context menu
        self._build_menu()

        # Mouse bindings
        self.label.bind("<Button-1>", self.start_drag)
        self.label.bind("<B1-Motion>", self.do_drag)
        self.label.bind("<ButtonRelease-1>", self.stop_drag)
        self.label.bind("<Double-Button-1>", self.on_double_click)
        self.label.bind("<Button-3>", self.show_menu)
        self.label.bind("<Motion>", self.on_hover_pat)

        # Optional real Windows System Tray (if pystray installed)
        self.tray_icon = start_system_tray(
            TRAY_ICON_PATH,
            on_toggle_visible=lambda: self.root.after(0, self.toggle_visibility),
            on_toggle_mute=lambda: self.root.after(0, self.toggle_sound),
            on_pomodoro=lambda: self.root.after(0, lambda: self.start_pomodoro("focus", POMODORO_FOCUS_MIN)),
            on_todo=lambda: self.root.after(0, self.todo.toggle),
            on_exit=lambda: self.root.after(0, self.exit_app),
        )

        # Start loops
        self.animate()
        self.physics_and_walk_loop()
        self.decide_next_state()
        self.watch_coding_events()
        self.watch_laptop_mood()

        self.root.mainloop()

    def _build_menu(self):
        self.menu = tk.Menu(self.root, tearoff=0)
        self.menu.add_command(label="Pin / Sit on Icon Here", command=self.pin_here)
        self.menu.add_separator()

        # Productivity submenu
        prod_menu = tk.Menu(self.menu, tearoff=0)
        prod_menu.add_command(label=f"Start Focus ({POMODORO_FOCUS_MIN} min)", command=lambda: self.start_pomodoro("focus", POMODORO_FOCUS_MIN))
        prod_menu.add_command(label=f"Start Break ({POMODORO_BREAK_MIN} min)", command=lambda: self.start_pomodoro("break", POMODORO_BREAK_MIN))
        prod_menu.add_command(label="Stop Pomodoro", command=self.stop_pomodoro)
        prod_menu.add_separator()
        prod_menu.add_command(label="Mini To-Do List", command=self.todo.toggle)
        self.menu.add_cascade(label="Productivity & Timer", menu=prod_menu)

        # Aesthetic activities submenu
        act_menu = tk.Menu(self.menu, tearoff=0)
        act_menu.add_command(label="Matcha Tea Break", command=lambda: self.start_aesthetic("tea", "Matcha break? 🍵"))
        act_menu.add_command(label="Quiet Reading", command=lambda: self.start_aesthetic("read", "Achhi kitaab chal rahi hai 📖"))
        act_menu.add_command(label="Sit Cutely", command=lambda: self.set_state("sit"))
        act_menu.add_command(label="Head-Pat Blush", command=self.trigger_head_pat)
        act_menu.add_command(label="Bow Apology (Ojigi)", command=self.start_bow)
        act_menu.add_command(label="Japanese Fan Dance", command=self.start_dance)
        act_menu.add_command(label="Sleep Now", command=lambda: self.set_state("sleep"))
        self.menu.add_cascade(label="Activities", menu=act_menu)

        # Outfits / Season switcher submenu
        outfit_menu = tk.Menu(self.menu, tearoff=0)
        for o_key, o_label in OUTFITS.items():
            outfit_menu.add_command(label=o_label, command=lambda k=o_key: self.switch_outfit(k))
        self.menu.add_cascade(label="Outfits / Season", menu=outfit_menu)

        # Coding reaction test submenu
        test_menu = tk.Menu(self.menu, tearoff=0)
        test_menu.add_command(label="Test Code Success", command=lambda: self.react_success())
        test_menu.add_command(label="Test Coding Error", command=lambda: self.react_error())
        self.menu.add_cascade(label="Test Reactions", menu=test_menu)

        self.menu.add_separator()
        self.sound_label_idx = self.menu.index("end") + 1
        self.menu.add_command(label="Sound: ON (Mute)", command=self.toggle_sound)
        self.menu.add_command(label="Hide Doll", command=self.toggle_visibility)
        self.menu.add_command(label="Reset to Corner", command=self.reset_position)
        self.menu.add_command(label="Exit", command=self.exit_app)

    def _load_saved_outfit(self):
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                    key = json.load(f).get("outfit", DEFAULT_OUTFIT)
                if key in OUTFITS:
                    return key
            except Exception:
                pass
        return DEFAULT_OUTFIT

    def _save_settings(self):
        try:
            with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump({"outfit": self.current_outfit}, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _load_all_animations(self, outfit_key=DEFAULT_OUTFIT):
        outfit_dir = os.path.join(GIF_DIR, outfit_key)
        fallback_dir = os.path.join(GIF_DIR, DEFAULT_OUTFIT)
        names = ("idle", "sit", "tea", "read", "pat", "dance", "bow", "cheer", "error", "sleep", "cry", "dragged")
        anims = {}
        for n in names:
            path = os.path.join(outfit_dir, f"{n}.gif")
            if not os.path.exists(path):
                path = os.path.join(fallback_dir, f"{n}.gif")
            anims[n] = load_gif_frames(path, DOLL_SIZE, CHROMA_RGB)

        walk_path = os.path.join(outfit_dir, "walk.gif")
        if not os.path.exists(walk_path):
            walk_path = os.path.join(fallback_dir, "walk.gif")
        anims["walk_right"] = load_gif_frames(walk_path, DOLL_SIZE, CHROMA_RGB, flip=False)
        anims["walk_left"] = load_gif_frames(walk_path, DOLL_SIZE, CHROMA_RGB, flip=True)
        return anims

    def switch_outfit(self, outfit_key):
        if outfit_key not in OUTFITS or outfit_key == self.current_outfit:
            return
        self.current_outfit = outfit_key
        self.animations = self._load_all_animations(outfit_key)
        self.frame_index = 0
        self._save_settings()
        self.sound.play("pat")
        self.say(OUTFITS[outfit_key], 2200)

    def _safe_clipboard(self):
        try:
            return self.root.clipboard_get()
        except Exception:
            return ""

    def toggle_sound(self):
        on = self.sound.toggle()
        self.menu.entryconfig(self.sound_label_idx, label="Sound: ON (Mute)" if on else "Sound: OFF (Unmute)")
        self.say("Sound ON 🔔" if on else "Sound Mute 🔕", 1800)

    def toggle_visibility(self):
        if self.visible:
            self.visible = False
            self.hide_bubble()
            self._hide_pomo_badge()
            self.root.withdraw()
            if self.tray_icon is None:
                self._show_hidden_dot()
        else:
            self.visible = True
            self._hide_hidden_dot()
            self.root.deiconify()
            self._update_pomo_badge()

    def _show_hidden_dot(self):
        self._hide_hidden_dot()
        self.hidden_dot = tk.Toplevel()
        self.hidden_dot.overrideredirect(True)
        self.hidden_dot.wm_attributes("-topmost", True)
        self.hidden_dot.geometry(f"34x34+{self.screen_w - 46}+{self.screen_h - 90}")
        btn = tk.Button(
            self.hidden_dot, text="🌸", font=("Segoe UI Emoji", 13),
            bg="#ffe3ec", fg="#5a2e40", bd=1, relief="solid",
            command=self.toggle_visibility, cursor="hand2",
        )
        btn.pack(fill="both", expand=True)

    def _hide_hidden_dot(self):
        if self.hidden_dot is not None:
            try:
                self.hidden_dot.destroy()
            except Exception:
                pass
            self.hidden_dot = None

    def say(self, text, duration_ms=2700):
        if not self.visible:
            return
        self.hide_bubble()
        self.bubble = tk.Toplevel(self.root)
        self.bubble.overrideredirect(True)
        self.bubble.wm_attributes("-topmost", True)
        lbl = tk.Label(
            self.bubble, text=text, font=("Segoe UI", 9, "bold"),
            bg="#fff6f8", fg="#4a2c3a", padx=10, pady=5, bd=1, relief="solid",
        )
        lbl.pack()
        self.bubble.update_idletasks()
        bw, bh = self.bubble.winfo_reqwidth(), self.bubble.winfo_reqheight()
        bx = max(8, min(self.screen_w - bw - 8, self.x + (DOLL_SIZE[0] - bw) // 2))
        by = max(8, self.y - bh + 2)
        self.bubble.geometry(f"+{bx}+{by}")
        self.bubble_timer = self.root.after(duration_ms, self.hide_bubble)

    def hide_bubble(self):
        if self.bubble_timer is not None:
            try:
                self.root.after_cancel(self.bubble_timer)
            except Exception:
                pass
            self.bubble_timer = None
        if self.bubble is not None:
            try:
                self.bubble.destroy()
            except Exception:
                pass
            self.bubble = None

    # --- Pomodoro Timer ---
    def start_pomodoro(self, mode, minutes):
        self.stop_pomodoro(silent=True)
        self.pomo_mode = mode
        self.pomo_remaining_sec = int(minutes * 60)
        self.sound.play("bell")
        if mode == "focus":
            self.start_aesthetic("read", f"Focus ON: {minutes} min 🎯")
        else:
            self.start_aesthetic("tea", f"Break time: {minutes} min 🍵")
        self._tick_pomodoro()

    def stop_pomodoro(self, silent=False):
        if self.pomo_job is not None:
            try:
                self.root.after_cancel(self.pomo_job)
            except Exception:
                pass
            self.pomo_job = None
        self.pomo_mode = None
        self.pomo_remaining_sec = 0
        self._hide_pomo_badge()
        if not silent:
            self.say("Timer band kar diya", 1800)

    def _tick_pomodoro(self):
        if self.pomo_remaining_sec <= 0:
            finished = self.pomo_mode
            self.stop_pomodoro(silent=True)
            self.sound.play("bell")
            if finished == "focus":
                self.start_aesthetic("tea", f"{POMODORO_FOCUS_MIN} min complete! Break le lo jii")
            else:
                self.react_success("Break khatam! Phir focus karein ")
            return
        self._update_pomo_badge()
        self.pomo_remaining_sec -= 1
        self.pomo_job = self.root.after(1000, self._tick_pomodoro)

    def _update_pomo_badge(self):
        if not self.visible or self.pomo_mode is None:
            self._hide_pomo_badge()
            return
        mins, secs = divmod(max(0, self.pomo_remaining_sec), 60)
        icon = "🎯" if self.pomo_mode == "focus" else "🍵"
        txt = f"{icon} {mins:02d}:{secs:02d}"
        if self.pomo_badge is None or not self.pomo_badge.winfo_exists():
            self.pomo_badge = tk.Toplevel(self.root)
            self.pomo_badge.overrideredirect(True)
            self.pomo_badge.wm_attributes("-topmost", True)
            self.pomo_lbl = tk.Label(
                self.pomo_badge, text=txt, font=("Segoe UI", 8, "bold"),
                bg="#ffe3ec", fg="#5a2e40", padx=7, pady=2, bd=1, relief="solid",
            )
            self.pomo_lbl.pack()
        else:
            self.pomo_lbl.config(text=txt)
        bx = max(8, min(self.screen_w - 75, self.x + DOLL_SIZE[0] // 2 - 32))
        by = min(self.screen_h - 32, self.y + DOLL_SIZE[1] - 6)
        self.pomo_badge.geometry(f"+{bx}+{by}")

    def _hide_pomo_badge(self):
        if self.pomo_badge is not None:
            try:
                self.pomo_badge.destroy()
            except Exception:
                pass
            self.pomo_badge = None

    def _on_todo_completed(self):
        self.react_success("Task complete! Shabash ✨")

    # --- Head-Pat Hover ---
    def on_hover_pat(self, event):
        if self.dragging or self.falling or self.state in ("cry", "error", "cheer", "pat"):
            return
        now = time.time()
        if now - self._last_pat_time < 8.0:
            return
        if event.y < DOLL_SIZE[1] * 0.42:
            if self._last_hover_x is not None and abs(event.x - self._last_hover_x) >= 6:
                self._pat_score += 1
            self._last_hover_x = event.x
            if self._pat_score >= 6:
                self._pat_score = 0
                self._last_pat_time = now
                self.trigger_head_pat()
        else:
            self._pat_score = max(0, self._pat_score - 1)

    def trigger_head_pat(self):
        self._cancel_timer()
        self.sound.play("pat")
        self.set_state("pat")
        self.say("Hehe, shukriya 🌸", 2200)
        self.action_timer = self.root.after(PAT_DURATION_MS, self.cheer_up)

    # --- Core State Actions ---
    def _cancel_timer(self):
        if self.action_timer is not None:
            try:
                self.root.after_cancel(self.action_timer)
            except Exception:
                pass
            self.action_timer = None

    def set_state(self, new_state):
        if new_state != self.state:
            self.state = new_state
            self.frame_index = 0

    def animate(self):
        frames, durations = self.animations[self.state]
        if self.frame_index >= len(frames):
            self.frame_index = 0
        if self.visible:
            self.label.config(image=frames[self.frame_index])
        delay = durations[self.frame_index]
        self.frame_index = (self.frame_index + 1) % len(frames)
        self.root.after(delay, self.animate)

    def pin_here(self):
        if DROP_IF_ICONS_HIDDEN and not are_desktop_icons_visible():
            self.say("Desktop icons off hain!", 2400)
            return
        self.falling = False
        self.perched_hwnd = None
        self.pinned_on_icon = True
        self.set_state("sit")

    def start_aesthetic(self, state, whisper=None):
        self._cancel_timer()
        self.set_state(state)
        if whisper:
            self.say(whisper, 2500)

    def react_error(self, msg=None):
        self._cancel_timer()
        self.sound.play("error")
        self.set_state("error")
        self.say(msg or random.choice(ERROR_MESSAGES), REACT_DURATION_MS - 400)
        self.action_timer = self.root.after(REACT_DURATION_MS, self.cheer_up)

    def react_success(self, msg=None):
        self._cancel_timer()
        self.sound.play("success")
        self.set_state("cheer")
        self.say(msg or random.choice(SUCCESS_MESSAGES), REACT_DURATION_MS - 400)
        self.action_timer = self.root.after(REACT_DURATION_MS, self.cheer_up)

    def start_crying(self):
        self._cancel_timer()
        self.sound.play("error")
        self.set_state("cry")
        self.say("Ohh yar apne gira diye", 2600)
        self.action_timer = self.root.after(CRY_DURATION_MS, self.start_bow)

    def start_bow(self):
        self._cancel_timer()
        self.set_state("bow")
        self.say("Gomen nasai 🙏", 2300)
        self.action_timer = self.root.after(BOW_DURATION_MS, self.cheer_up)

    def start_dance(self):
        self._cancel_timer()
        self.set_state("dance")
        self.action_timer = self.root.after(DANCE_DURATION_MS, self.cheer_up)

    def cheer_up(self):
        self._cancel_timer()
        if not self.dragging and not self.falling:
            self.set_state("sit" if (self.pinned_on_icon or self.perched_hwnd) else "idle")

    # --- Laptop-Aware Mood Loop (Battery / Night / Stretch) ---
    def watch_laptop_mood(self):
        if BATTERY_WATCH_ENABLED:
            info = get_battery_status()
            pct, charging = info["percent"], info["charging"]
            if pct is not None and charging is not None:
                if pct <= LOW_BATTERY_PCT and not charging and not self.low_battery_warned:
                    self.low_battery_warned = True
                    self.react_error(f"Battery {pct}% hai! Charger laga lo 🔋")
                elif charging and self.last_charging_state is False and self.low_battery_warned:
                    self.low_battery_warned = False
                    self.react_success("Charging shuru! Shukriya ⚡")
                elif pct > LOW_BATTERY_PCT + 10:
                    self.low_battery_warned = False
                self.last_charging_state = charging

        if is_late_night(LATE_NIGHT_START_HOUR, LATE_NIGHT_END_HOUR) and not self.late_night_greeted:
            self.late_night_greeted = True
            self.start_aesthetic("sleep", "Raat kaafi ho gayi, aaram karo 🌙")

        if time.time() - self.last_stretch_ts >= STRETCH_REMINDER_MIN * 60:
            self.last_stretch_ts = time.time()
            if self.state not in ("sleep", "cry", "error", "cheer"):
                self.start_aesthetic("tea", "Thoda stretch & paani pi lo 🌿")

        self.root.after(30000, self.watch_laptop_mood)  # Check every 30s

    def watch_coding_events(self):
        if os.path.exists(EVENT_FILE):
            try:
                with open(EVENT_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                ts = float(data.get("ts", 0))
                if ts > self.last_event_ts:
                    self.last_event_ts = ts
                    kind = data.get("kind", "")
                    msg = data.get("message") or None
                    if kind in ("err", "error"):
                        self.react_error(msg)
                    elif kind in ("ok", "success", "cheer"):
                        self.react_success(msg)
                    elif kind in ("tea", "read"):
                        self.start_aesthetic(kind, msg)
                    elif kind == "pat":
                        self.trigger_head_pat()
                    elif kind == "bow":
                        self.start_bow()
            except Exception:
                pass

        if CLIPBOARD_CODING_WATCH and not self.dragging:
            clip = self._safe_clipboard()
            if clip and clip != self.last_clipboard:
                self.last_clipboard = clip
                kind = classify_clipboard_text(clip)
                if kind == "error":
                    self.react_error()
                elif kind == "success":
                    self.react_success()

        self.root.after(900, self.watch_coding_events)

    def _find_window_surface(self, foot_x, old_bottom, new_bottom):
        if not SIT_ON_WINDOWS:
            return None
        windows = get_open_app_windows(self.hwnd, self.screen_w, self.screen_h)
        best = None
        for win in windows:
            if win["left"] - 20 <= foot_x <= win["right"] + 20:
                if old_bottom <= win["top"] + 24 <= new_bottom + 24:
                    if best is None or win["top"] < best["top"]:
                        best = win
        return best

    def _sync_perched_window(self):
        if self.perched_hwnd is None:
            return self.ground_y
        windows = get_open_app_windows(self.hwnd, self.screen_w, self.screen_h)
        for win in windows:
            if win["hwnd"] == self.perched_hwnd:
                foot_x = self.x + DOLL_SIZE[0] // 2
                if win["left"] - 35 <= foot_x <= win["right"] + 35:
                    self.perch_left = win["left"]
                    self.perch_right = win["right"]
                    return win["top"] - DOLL_SIZE[1] + 12
                else:
                    break
        self.perched_hwnd = None
        self.falling = True
        self.fall_start_y = self.y
        self.set_state("dragged")
        return self.ground_y

    def physics_and_walk_loop(self):
        if self.visible and not self.dragging:
            if self.pinned_on_icon and DROP_IF_ICONS_HIDDEN and not are_desktop_icons_visible():
                self.pinned_on_icon = False
                if self.y < self.ground_y:
                    self.falling = True
                    self.fall_start_y = self.y
                    self.set_state("dragged")

            if self.falling and GRAVITY_ENABLED:
                old_bottom = self.y + DOLL_SIZE[1] - 12
                next_y = min(self.ground_y, self.y + GRAVITY_STEP)
                new_bottom = next_y + DOLL_SIZE[1] - 12
                foot_x = self.x + DOLL_SIZE[0] // 2

                win = self._find_window_surface(foot_x, old_bottom, new_bottom)
                if win is not None and next_y < self.ground_y:
                    self.y = win["top"] - DOLL_SIZE[1] + 12
                    self.perched_hwnd = win["hwnd"]
                    self.perch_left = win["left"]
                    self.perch_right = win["right"]
                    self.falling = False
                    self.set_state("sit")
                    self.root.geometry(f"+{self.x}+{self.y}")
                else:
                    self.y = next_y
                    self.root.geometry(f"+{self.x}+{self.y}")
                    if self.y >= self.ground_y:
                        self.falling = False
                        self.perched_hwnd = None
                        if self.y - self.fall_start_y >= CRY_FALL_DISTANCE:
                            self.start_crying()
                        else:
                            self.set_state("idle")
            elif not self.pinned_on_icon:
                if self.perched_hwnd is not None:
                    target_y = self._sync_perched_window()
                    if not self.falling and target_y != self.y:
                        self.y = target_y
                        self.root.geometry(f"+{self.x}+{self.y}")
                if not self.falling:
                    left_bound = 0 if self.perched_hwnd is None else max(0, self.perch_left - 25)
                    right_bound = (
                        self.screen_w - DOLL_SIZE[0]
                        if self.perched_hwnd is None
                        else min(self.screen_w - DOLL_SIZE[0], self.perch_right - DOLL_SIZE[0] + 25)
                    )
                    if self.state == "walk_right":
                        self.x += WALK_SPEED
                        if self.x > right_bound:
                            self.set_state("walk_left")
                        self.root.geometry(f"+{self.x}+{self.y}")
                    elif self.state == "walk_left":
                        self.x -= WALK_SPEED
                        if self.x < left_bound:
                            self.set_state("walk_right")
                        self.root.geometry(f"+{self.x}+{self.y}")

        self.root.after(42, self.physics_and_walk_loop)

    def decide_next_state(self):
        if self.visible and not self.dragging and not self.falling and self.state not in ("cry", "bow", "dance", "error", "cheer", "pat"):
            late = is_late_night(LATE_NIGHT_START_HOUR, LATE_NIGHT_END_HOUR)
            if self.pinned_on_icon or self.perched_hwnd is not None:
                choices = ["sleep", "sleep", "tea", "read", "sit"] if late else ["sit", "tea", "tea", "read", "read", "sleep", "idle"]
            else:
                choices = ["sleep", "sleep", "tea", "read", "idle"] if late else ["idle", "tea", "read", "read", "sit", "walk_left", "walk_right", "sleep"]

            next_state = random.choice(choices)
            if next_state == "sleep":
                self.set_state("sleep")
                wait_ms = random.randint(*SLEEP_DURATION_RANGE)
            else:
                self.set_state(next_state)
                if next_state in ("tea", "read") and random.random() < 0.16:
                    self.say(random.choice(AESTHETIC_WHISPERS), 2400)
                wait_ms = random.randint(*ACTIVE_DURATION_RANGE)
        else:
            wait_ms = 2600

        self.root.after(wait_ms, self.decide_next_state)

    def start_drag(self, event):
        self._cancel_timer()
        self.hide_bubble()
        self.dragging = True
        self.falling = False
        self.pinned_on_icon = False
        self.perched_hwnd = None
        self.drag_offset_x = event.x
        self.drag_offset_y = event.y
        self.set_state("dragged")

    def do_drag(self, event):
        self.x = self.root.winfo_x() + (event.x - self.drag_offset_x)
        self.y = self.root.winfo_y() + (event.y - self.drag_offset_y)
        self.root.geometry(f"+{self.x}+{self.y}")

    def stop_drag(self, event):
        self.dragging = False
        if event.state & 0x0001:
            self.pin_here()
            return
        foot_x = self.x + DOLL_SIZE[0] // 2
        bottom_y = self.y + DOLL_SIZE[1] - 12
        win = self._find_window_surface(foot_x, bottom_y - 36, bottom_y + 18)
        if win is not None:
            self.y = win["top"] - DOLL_SIZE[1] + 12
            self.perched_hwnd = win["hwnd"]
            self.perch_left = win["left"]
            self.perch_right = win["right"]
            self.falling = False
            self.set_state("sit")
            self.root.geometry(f"+{self.x}+{self.y}")
        elif GRAVITY_ENABLED and self.y < self.ground_y:
            self.falling = True
            self.fall_start_y = self.y
            self.set_state("dragged")
        else:
            self.set_state("idle")

    def on_double_click(self, event):
        if self.state in ("cry", "error"):
            self.start_bow()
        elif self.state == "sleep":
            self.set_state("idle")
        else:
            self.start_aesthetic(random.choice(["tea", "read"]))

    def reset_position(self):
        self._cancel_timer()
        self.falling = False
        self.pinned_on_icon = False
        self.perched_hwnd = None
        self.x = self.screen_w - DOLL_SIZE[0] - 100
        self.y = self.ground_y
        self.root.geometry(f"+{self.x}+{self.y}")
        self.set_state("idle")

    def show_menu(self, event):
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    def exit_app(self):
        self.hide_bubble()
        self._hide_pomo_badge()
        self._hide_hidden_dot()
        if self.tray_icon is not None:
            try:
                self.tray_icon.stop()
            except Exception:
                pass
        self.root.destroy()


if __name__ == "__main__":
    SakuraPixarDollV7()
