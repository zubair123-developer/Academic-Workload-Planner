@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\streamlit.exe (
  echo Install first: py -m venv .venv ^& .venv\Scripts\python.exe -m pip install -r requirements.txt
  pause
  exit /b 1
)
.venv\Scripts\streamlit.exe run frontend\streamlit_app.py
pause
