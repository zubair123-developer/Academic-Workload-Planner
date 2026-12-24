@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  echo Install first: py -m venv .venv ^& .venv\Scripts\python.exe -m pip install -r requirements.txt
  pause
  exit /b 1
)
if not exist .env (
  echo Missing .env. Copy .env.example to .env and set JWT_SECRET_KEY.
  pause
  exit /b 1
)
.venv\Scripts\python.exe backend\app.py
pause
