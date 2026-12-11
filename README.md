<<<<<<< HEAD
# RD Income Limit Package Generator (Web)

**Angular 19** + **FastAPI** backend over the unchanged Python logic in `../RD_Income_Limit_Tool/`.

## Quick start

1. Python 3.11+ and Node.js LTS.
2. `scripts\setup.bat` (once).
3. `scripts\start.bat`.
4. Open http://localhost:4211 (API on http://127.0.0.1:8011).

SharePoint master files download on first use; sign in to Microsoft 365 on Windows.

## Production

```text
scripts\build-production.bat
```

Then run the API with `RD_INCOME_SERVE_FRONTEND=1` and `RD_INCOME_ENV=production`. See `backend\.env.example`.

## Tests

```text
cd backend
.venv\Scripts\activate
python -m pytest ..\tests -q
```
=======
# RdIncomeLimitTool
>>>>>>> 52b4678501e0064d6a686a4df077db5edb22bba1
