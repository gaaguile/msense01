# Workflow flowcharts

Diagrams are Mermaid, embedded in Markdown. GitHub renders them, so no Python package is needed. Update them in the same PR that changes the process they describe.

## Change delivery

How a change gets from a local branch to `main`.

```mermaid
flowchart TD
    A[Create branch from main] --> B[Edit code and docs]
    B --> C[Run pytest locally in msense01 env]
    C -->|fails| B
    C -->|passes| D[Commit with clear message]
    D --> E[Push branch and open PR]
    E --> F[CI runs on pull request]
    F -->|red| B
    F -->|green| G{Owner asked to merge?}
    G -->|no| H[PR stays open for review]
    G -->|yes| I[Merge PR into main]
    I --> J[CI runs on main]
```

## CI pipeline

What `.github/workflows/ci.yml` does on each run.

```mermaid
flowchart LR
    T[Trigger: pull_request or push to main] --> R[Start ubuntu-22.04 runner]
    R --> C[Checkout repo]
    C --> P[Set up Python 3.8]
    P --> I[pip install -e .[dev]]
    I --> X[python -m pytest]
    X -->|exit 0| OK[Check green]
    X -->|test failure| NO[Check red]
```

## Local setup

How a new machine gets the project environment.

```mermaid
flowchart TD
    A[Install Miniconda] --> B[conda create -n msense01 with python=3.8 from conda-forge]
    B --> C[conda activate msense01]
    C --> D[python -m pip install -e .[dev]]
    D --> E[python -m pytest]
```
