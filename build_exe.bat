@echo off
setlocal
cd /d "%~dp0"
if errorlevel 1 exit /b 1

python -m PyInstaller --noconfirm --clean --onefile --windowed --name LittleStar main.py
if errorlevel 1 exit /b %errorlevel%

echo.
echo Build complete: dist\LittleStar.exe
