# Diagramas de flujo del proceso

Los diagramas están escritos en Mermaid, incrustados en Markdown. GitHub los renderiza, así que no se necesita ningún paquete de Python. Actualícelos en el mismo PR que cambie el proceso que describen.

## Entrega de cambios

Cómo un cambio pasa de una rama local a `main`.

```mermaid
flowchart TD
    A[Crear rama desde main] --> B[Editar código y documentación]
    B --> C[Ejecutar pytest localmente en el entorno msense01]
    C -->|falla| B
    C -->|pasa| D[Hacer commit con mensaje claro]
    D --> E[Subir la rama y abrir PR]
    E --> F[CI se ejecuta en el pull request]
    F -->|rojo| B
    F -->|verde| G{¿El responsable pidió fusionar?}
    G -->|no| H[El PR queda abierto para revisión]
    G -->|sí| I[Fusionar PR en main]
    I --> J[CI se ejecuta en main]
```

## Pipeline de CI

Qué hace `.github/workflows/ci.yml` en cada ejecución.

```mermaid
flowchart LR
    T[Disparador: pull_request o push a main] --> R[Iniciar runner ubuntu-22.04]
    R --> C[Descargar el repositorio]
    C --> P[Configurar Python 3.8]
    P --> I[pip install -e .[dev]]
    I --> X[python -m pytest]
    X -->|código 0| OK[Check en verde]
    X -->|falla una prueba| NO[Check en rojo]
```

## Configuración local

Cómo una máquina nueva obtiene el entorno del proyecto.

```mermaid
flowchart TD
    A[Instalar Miniconda] --> B[conda create -n msense01 con python=3.8 desde conda-forge]
    B --> C[conda activate msense01]
    C --> D[python -m pip install -e .[dev]]
    D --> E[python -m pytest]
```
