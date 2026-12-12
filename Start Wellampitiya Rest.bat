@echo off
cd /d "%~dp0"
where pythonw >nul 2>nul
if errorlevel 1 (
  echo Python is not available on this PC.
  echo A standalone Windows app package is needed for this computer.
  pause
  exit /b 1
)
start "" pythonw "%~dp0main.py"
