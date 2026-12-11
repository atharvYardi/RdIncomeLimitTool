@echo off
cd /d "%~dp0backend"
set PYTHONPATH=%CD%
python -m pip install -q -r "..\RD_Income_Limit_Tool\requirements.txt" -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
