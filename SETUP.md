# RD Income Limit Web — Setup

Prerequisites: **Python 3.11+**, **Node.js LTS**, access to `../RD_Income_Limit_Tool/`.

## One-time setup

```bat
cd angular-rd-income-tool
scripts\setup.bat
```

Or manually:

1. `python -m venv backend\.venv`
2. `backend\.venv\Scripts\activate`
3. `pip install -r backend\requirements.txt`
4. `pip install -r ..\RD_Income_Limit_Tool\requirements.txt` (SharePoint / Excel stack)
5. `cd frontend && npm install`

## Run

```bat
scripts\start.bat
```

- UI: http://localhost:4200  
- API: http://127.0.0.1:8000/docs  

## Tests

```bat
cd backend
set PYTHONPATH=%CD%
..\.venv\Scripts\python -m pytest -q ..\tests
```

Frontend build:

```bat
cd frontend
npm run build
```
