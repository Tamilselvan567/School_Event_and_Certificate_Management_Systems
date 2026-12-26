@echo off
REM Double-click this file to start the school portal on Windows.
cd /d "%~dp0"
title Motilal School Event Portal
where py >nul 2>nul
if %errorlevel%==0 (set PY=py) else (set PY=python)
%PY% --version >nul 2>nul
if errorlevel 1 (
  echo Python was not found. Please install Python 3.11 or newer from https://www.python.org/downloads/
  echo IMPORTANT: tick "Add python.exe to PATH" during installation. Then double-click this file again.
  pause
  exit /b 1
)
REM Stop Streamlit asking for an e-mail address the first time
if not exist "%USERPROFILE%\.streamlit\credentials.toml" (
  mkdir "%USERPROFILE%\.streamlit" >nul 2>nul
  (echo [general]& echo email = "") > "%USERPROFILE%\.streamlit\credentials.toml"
)
echo Installing what the portal needs (only slow the first time)...
%PY% -m pip install -r requirements.txt
if errorlevel 1 (
  echo Install failed. Check your internet connection and try again.
  pause
  exit /b 1
)
echo.
echo Starting the portal. Your browser will open at http://localhost:8501
echo Keep this window open while people use the portal. Close it to stop.
%PY% -m streamlit run app.py
pause
