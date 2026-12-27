@echo off
cd /d "%~dp0"
if exist venv\Scripts\pythonw.exe (
    start "" venv\Scripts\pythonw.exe desktop_doll.py
) else (
    start "" pythonw desktop_doll.py
)
