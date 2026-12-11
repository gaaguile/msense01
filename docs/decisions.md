# Decisions

Newest first.

## 2026-12-11 — numpy and pandas as runtime dependencies

- Pinned to the newest releases that support Python 3.8: `numpy>=1.24,<1.25` (1.24.4) and `pandas>=2.0,<2.1` (2.0.3). Newer releases dropped Python 3.8.

## 2026-12-11 — Blank Python 3.8 project scaffold

- Python 3.8 target (`requires-python = ">=3.8,<3.9"`). Installed Python 3.8.10 via winget for verification.
- `src/` layout with setuptools; pytest as the only dev dependency.
- No spec or PRD carried over from earlier projects. `docs/spec.md` is not written yet: it will be written from the brainstormed design once the project's purpose is defined.
- Existing `src/MTL New Hire Coding Exercise.xlsx` left untouched.
