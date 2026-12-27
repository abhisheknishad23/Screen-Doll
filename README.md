# Sakura — 3D Pixar-Style Desktop Companion

A lightweight, aesthetic, interactive desktop pet built with **Python**, **Tkinter**, and **Pillow**. Sakura sits on your desktop icons and open app windows, strolls calmly across your screen, reacts to coding errors and successful runs, reminds you to take breaks, and lets you switch outfits live—all without getting in your way.

---

## Features

### Aesthetic Animations & Outfit Switcher
- **3 Built-in 3D Pixar-Style Outfits** (live switch via right-click without restarting, saved in `settings.json`):
  - **Pink Sakura Kimono** — Full 14-animation pack
  - **Night Indigo Yukata** — Midnight blue star & moon yukata (`idle`, `sit`, `tea`, `read`, `sleep`)
  - **Winter Sweater** — Cozy cream cable-knit sweater, scarf & boots (`idle`, `sit`, `tea`, `read`, `sleep`)
- **Calm, Natural Behavior** — Realistic 2-frame upright walking stride, **Matcha Tea Break**, **Quiet Reading**, sleeping with floating `Zzz`, **Japanese Fan Dance**, and polite **Bow Apology (`Ojigi`)**.
- **Interactive Reactions** — Move your cursor over her head for a **Head-Pat Blush** reaction with soft floating hearts.

### Desktop & Window Physics
- **Open App Window Perching** — Drop Sakura on top of any non-maximized Windows app (Chrome, VS Code, Notepad, Explorer) and she sits right on its top edge.
- **Desktop Icon Pinning** — Hold `Shift` while dropping her on a desktop icon (or right-click → **Pin / Sit on Icon Here**). If you hide desktop icons (`Show desktop icons` OFF), she detects it and drops to the taskbar!
- **Fall Reaction** — Dropping her from height (`>= 140px`) triggers an adorable **Angry Pout** animation (double-click to make her bow and calm down).

### Productivity & Coding Companion
- **Coding Error & Success Reactions** — Watches your clipboard for error logs (`Traceback`, `SyntaxError`, `TypeError`, etc.) or success output (`successfully`, `0 errors`, `passed`, `server running`) and reacts with animated poses, speech bubbles, and wind-chime audio.
- **Direct Terminal Trigger (`notify.py`)** — Send instant reactions from any terminal or script.
- **Pomodoro Focus Timer** — Built-in `25 min Focus` / `5 min Break` countdown badge with chime notifications.
- **Mini To-Do Sticky Note** — Persistent pastel checklist (`todos.json`) that celebrates when you complete a task.

### Smart Laptop Awareness & Audio
- **Battery & Charging Alerts** — Warns gently when unplugged battery drops to `≤ 20%` and cheers when plugged back in.
- **Late-Night Mode & Stretch Reminders** — Switches to cozy sleep mode after `11 PM` and reminds you to stretch every `45 min`.
- **Procedural Wind-Chime Audio** — Soft synthesized WAV chimes using built-in `winsound` with a quick **Mute / Unmute** toggle.
- **Single-Instance Lock** — Prevents duplicate dolls from opening on accidental double-clicks.
- **Optional System Tray Icon** — Auto-enables a taskbar tray icon if `pystray` is installed (gracefully falls back to a mini floating `🌸` dock button otherwise).

---

## Project Structure

```text
sakura-desktop-doll/
├── desktop_doll.py        # Main app, loops, drag/drop physics & state machine
├── config.py              # Size, speed, outfits, timings & PyInstaller paths
├── gif_loader.py          # Transparent GIF frame loader with crisp alpha keying
├── window_helper.py       # Open window tracking, icon visibility & mutex lock
├── system_monitor.py      # Battery, charging & late-night detection
├── coding_watcher.py      # Regex classifier for coding error/success clipboard text
├── notify.py              # CLI/script hook to trigger Sakura reactions directly
├── sound_fx.py            # Async WAV chime player (built-in winsound)
├── todo_manager.py        # Persistent floating Mini To-Do card
├── tray_helper.py         # Optional Windows System Tray icon (pystray)
├── build_exe.bat          # One-click PyInstaller .exe builder
├── run_windows.bat        # Silent launcher (no console window)
├── requirements.txt       # Python dependencies
└── assets/
    ├── gifs/
    │   ├── pink_sakura/
    │   ├── night_yukata/
    │   └── winter_sweater/
    ├── sounds/
    └── tray_icon.png
```

---

## Quick Start

```powershell
# 1. Clone the repository
git clone [https://github.com/abhisheknishad23/Screen-Doll.git](https://github.com/abhisheknishad23/Screen-Doll.git)
cd Screen-Doll

# 2. Create & activate virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run Sakura
python desktop_doll.py
```

*(Optional: run `pip install pystray` if you want a real Windows taskbar system tray icon.)*

---

## Controls

| Action | Result |
| --- | --- |
| **Drag & Drop** | Move Sakura anywhere; drop on an open app window to perch |
| **Shift + Drop** | Pin Sakura on top of a desktop icon (drops if icons are hidden) |
| **Hover over head** | Gentle head-pat blush reaction |
| **Double-click** | Calm down / bow (`angry`/`cry`/`error`), wake up (`sleep`), or switch to `tea`/`read` |
| **Right-click** | Open menu (Outfits, Pomodoro, To-Do, Activities, Test Reactions, Mute, Hide, Exit) |

---

## Direct Terminal Hook (`notify.py`)

Trigger reactions straight from PowerShell or Python scripts without copying text:

```powershell
python notify.py ok "Build passed!"
python notify.py err "SyntaxError on line 12"
python notify.py angry "Hey!"
python notify.py tea "Matcha break"
```

Example PowerShell wrapper for running any script:

```powershell
python app.py; if ($LASTEXITCODE -eq 0) { python notify.py ok "Run succeeded!" } else { python notify.py err "Check traceback!" }
```

---

## Build Standalone `.exe` (Windows)

Run `build_exe.bat`, or execute directly in PowerShell:

```powershell
python -m pip install pyinstaller pillow
python -m PyInstaller --noconsole --onefile --name "SakuraDoll" --add-data "assets;assets" --hidden-import "PIL._tkinter_finder" desktop_doll.py
```

Your standalone executable will be generated at `dist/SakuraDoll.exe`.
> **Tip:** Open `dist/` in **Windows File Explorer** (not inside VS Code's editor) to launch `SakuraDoll.exe`.

### Auto-Start on Laptop Boot
1. Press `Win + R`, type `shell:startup`, and press **Enter**.
2. Hold `Alt` and drag `dist/SakuraDoll.exe` into the Startup folder to create a shortcut.

---

## Adding a Custom Outfit

1. Create a folder under `assets/gifs/<outfit_name>/`.
2. Add transparent GIFs matching filenames like `idle.gif`, `sit.gif`, `tea.gif`, `read.gif`, `sleep.gif` *(any missing GIFs automatically fall back to `pink_sakura`)*.
3. Register the outfit in `config.py`:
   ```python
   OUTFITS = {
       "pink_sakura": "Pink Sakura Kimono 🌸",
       "night_yukata": "Night Indigo Yukata 🌙",
       "winter_sweater": "Winter Sweater ❄️",
       "<outfit_name>": "My Custom Outfit ✨",
   }
   ```
4. Rebuild `SakuraDoll.exe` if you are running the packaged executable.

---

## License

MIT License — feel free to customize, remix, and share your own desktop companion!
