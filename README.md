# msense01

Blank Python 3.8 project. Layout:

- `src/msense01/` – package code
- `tests/` – pytest tests
- `docs/decisions.md` – dated decision log (newest first)

## Setup (Windows PowerShell)

```powershell
py -3.8 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

## Test

```powershell
python -m pytest
```
