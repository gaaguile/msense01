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
    P --> I["pip install -e .[dev]"]
    I --> X[python -m pytest]
    X -->|código 0| OK[Check en verde]
    X -->|falla una prueba| NO[Check en rojo]
```

## Generación del informe

Cómo el libro de Excel se convierte en la página HTML con sus tres pestañas.

```mermaid
flowchart TD
    X[(src/MTL New Hire Coding Exercise.xlsx)] --> L[load_sheets: lee las hojas]
    L --> BH[BH Data]
    L --> CD[Column Descriptions]
    L --> BD[Bucket Data]
    BH --> F[build_bh_plan_view: figura Plotly de la vista BH]
    CD --> DS[load_descriptions: diccionario de descripciones]
    BD --> EDA[build_eda_payload: datos de Exploratory Analysis]
    DS --> EDA
    BD --> BP[build_bucket_plan_payload: coordenadas, leyes y filtros]
    DS --> BP
    F --> P[build_report_page: inserta los datos y Plotly.js en la plantilla]
    EDA --> P
    BP --> P
    P --> O[(msense01_report.html: página independiente)]
```

## Configuración local

Cómo una máquina nueva obtiene el entorno del proyecto.

```mermaid
flowchart TD
    A[Instalar Miniconda] --> B[conda create -n msense01 con python=3.8 desde conda-forge]
    B --> C[conda activate msense01]
    C --> D["python -m pip install -e .[dev]"]
    D --> E[python -m pytest]
```
