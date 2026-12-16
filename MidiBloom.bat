@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title midi bloom

echo.
echo   ==========================================================
echo     midi bloom  -  MIDI visualizer + audio to MIDI
echo   ==========================================================
echo.

if not exist ".venv\Scripts\python.exe" goto setup

:run
echo [run] Starting server... the browser opens automatically.
echo       Keep this window open. Close it to stop.
echo.
".venv\Scripts\python.exe" transcribe_server.py
echo.
echo Server stopped.
pause
goto :eof

:setup
echo [setup] First run: creating the Python environment.
echo         This downloads PyTorch (~2.5 GB) ONE time. Please be patient.
echo.
set "PYCMD=py -3.14"
py -3.14 --version >nul 2>nul || set "PYCMD=python"
%PYCMD% -m venv .venv
if not exist ".venv\Scripts\python.exe" (
  echo.
  echo   Could not create the environment.
  echo   Install Python 3.12-3.14 from https://www.python.org/downloads/ and run again.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -m pip install --upgrade pip
echo [setup] Installing PyTorch (CUDA build)...
".venv\Scripts\python.exe" -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu128 --timeout 600 --retries 30 --resume-retries 20
echo [setup] Installing remaining packages...
".venv\Scripts\python.exe" -m pip install -r requirements.txt --timeout 600 --retries 30 --resume-retries 20
echo [setup] Done.
echo.
goto run
