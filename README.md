# msense01

Blank Python 3.8 project. Layout:

- `src/msense01/` – package code; `data.py` loads the Bucket Data, BH Data and Column Descriptions sheets from the workbook into pandas DataFrames (`load_sheets(path)`)
- `tests/` – pytest tests
- `docs/decisions.md` – dated decision log (newest first)
- `docs/workflow.md` – Mermaid flowcharts for change delivery, CI, and local setup

## Setup (Anaconda / Miniconda, Windows PowerShell)

Anaconda's `defaults` channel needs its Terms of Service accepted, so the env is built from `conda-forge` only:

```powershell
conda create -n msense01 --override-channels -c conda-forge python=3.8 pip -y
conda activate msense01
python -m pip install -e ".[dev]"
```

`environment.yml` records the same spec (Python 3.8, conda-forge, editable install with dev extras).

## Run the BH Data plan view

```powershell
conda activate msense01
python -m msense01 "src\MTL New Hire Coding Exercise.xlsx" --out bh_plan_view.html
```

This writes an interactive HTML file and prints its full path. Open it in a browser. Plotly.js loads from a CDN, so the browser needs internet access.

## Test

```powershell
python -m pytest
```
