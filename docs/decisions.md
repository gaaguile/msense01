# Decisions

Newest first.

## 2026-12-11 — Command-line entry point

- `python -m msense01 WORKBOOK [--out PATH]` reads the BH Data sheet and writes the plan view as standalone HTML. The default output is `bh_plan_view.html` in the current folder.
- The workbook path is a required argument, because the workbook is untracked and not part of the repo.

## 2026-12-11 — Plan view legends and full-number axes

- Colour bar titles describe each grade: `bh_cu_%` as Copper % and `bh_mo_%` as Molybdenum %, both from laboratory assay of the blasthole.
- Axis ticks use plotly `tickformat="d"`, so coordinates read 84000 rather than 84k.

## 2026-12-11 — BH Data plan view built with plotly

- `msense01.data.build_bh_plan_view(bh)` returns a plotly figure: x_coord against y_coord, one trace per bench, coloured by Cu (`bh_cu_%`) with a dropdown to switch to Mo (`bh_mo_%`). The Bench dropdown shows one bench at a time, with no "All benches" option.
- Hover shows full values (no rounding) for blasthole_ref_no, blasthole_pattern, x_coord, y_coord, z_coord, bh_cu_% and bh_mo_%.
- This branch is based on `feat/data-loader` (PR #6), which adds `data.py`. Until #6 merges, the PR diff includes its commit.

## 2026-12-11 — Workbook loader takes a path, is not tied to the file

- `msense01.data.load_sheets(path)` reads the three sheets into a dict of DataFrames. The path is an argument, not a default, because the workbook is untracked and CI doesn't have it.
- Tests build a small workbook in a temp folder, so they run in CI without the real data.

## 2026-12-11 — openpyxl as runtime dependency

- `openpyxl>=3.1,<3.2` (3.1.5 installed). pandas needs it to read `.xlsx` files. Its metadata declares `Requires-Python >=3.8`.
- This branch is based on `deps/plotly` (PR #4), which is based on `deps/numpy-pandas` (PR #3). Until #3 and #4 merge, the PR diff includes their commits.

## 2026-12-11 — plotly as runtime dependency

- `plotly>=7.1,<8` (7.1.0 installed). Its metadata declares `Requires-Python >=3.8`, so it supports the project's target.
- Charts can be exported as standalone HTML (`write_html`). Cloudflare Pages can host those files, but not Dash apps. Deployment is deferred.
- This branch is based on `deps/numpy-pandas` (PR #3). Its PR will include the numpy/pandas commit until #3 merges.

## 2026-12-11 — numpy and pandas as runtime dependencies

- Pinned to the newest releases that support Python 3.8: `numpy>=1.24,<1.25` (1.24.4) and `pandas>=2.0,<2.1` (2.0.3). Newer releases dropped Python 3.8.

## 2026-12-11 — Mermaid flowcharts in Markdown, no Python package

- Diagrams are Mermaid code blocks in `docs/workflow.md`. GitHub renders them natively, so no Python library (such as `mermaid-py`) or Node tooling is added.
- Rendering was not checked locally; it is checked on the GitHub PR page.

## 2026-12-11 — Blank Python 3.8 project scaffold

- Python 3.8 target (`requires-python = ">=3.8,<3.9"`). Installed Python 3.8.10 via winget for verification.
- `src/` layout with setuptools; pytest as the only dev dependency.
- No spec or PRD carried over from earlier projects. `docs/spec.md` is not written yet: it will be written from the brainstormed design once the project's purpose is defined.
- Existing `src/MTL New Hire Coding Exercise.xlsx` left untouched.
