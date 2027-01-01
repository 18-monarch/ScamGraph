@echo off
setlocal
cd /d "%~dp0"
if not exist .venv (
  py -3 -m venv .venv 2>nul
  if errorlevel 1 python -m venv .venv
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
if errorlevel 1 exit /b 1
if not exist data mkdir data
set SCAMGRAPH_SEED_DEMO=true
set SCAMGRAPH_COOKIE_SECURE=false
python -m uvicorn vercel_app:app --reload --host 127.0.0.1 --port 8000
