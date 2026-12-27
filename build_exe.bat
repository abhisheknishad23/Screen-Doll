@echo off
echo Building SakuraDoll.exe ...
pip install pyinstaller pillow >nul
pyinstaller --noconsole --onefile --name "SakuraDoll" --add-data "assets;assets" desktop_doll.py
echo.
echo Done! Check the "dist" folder for SakuraDoll.exe
pause
