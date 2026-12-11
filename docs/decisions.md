# Decisions

Newest first.

## 2026-12-11 — Mermaid flowcharts in Markdown, no Python package

- Diagrams are Mermaid code blocks in `docs/workflow.md`. GitHub renders them natively, so no Python library (such as `mermaid-py`) or Node tooling is added.
- Rendering was not checked locally; it is checked on the GitHub PR page.

## 2026-12-11 — Blank Python 3.8 project scaffold

- Python 3.8 target (`requires-python = ">=3.8,<3.9"`). Installed Python 3.8.10 via winget for verification.
- `src/` layout with setuptools; pytest as the only dev dependency.
- No spec or PRD carried over from earlier projects. `docs/spec.md` is not written yet: it will be written from the brainstormed design once the project's purpose is defined.
- Existing `src/MTL New Hire Coding Exercise.xlsx` left untouched.
