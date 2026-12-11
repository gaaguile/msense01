# msense01

Proyecto base en Python 3.8. Estructura:

- `src/msense01/` – código del paquete; `data.py` carga las hojas Bucket Data, BH Data y Column Descriptions del libro en DataFrames de pandas (`load_sheets(path)`)
- `tests/` – pruebas con pytest
- `docs/decisions.md` – registro de decisiones con fecha (la más reciente primero)
- `docs/workflow.md` – diagramas de flujo en Mermaid para el flujo de cambios, CI y configuración local

## Configuración (Anaconda / Miniconda, PowerShell de Windows)

El canal `defaults` de Anaconda exige aceptar sus Términos de Servicio, así que el entorno se crea solo desde `conda-forge`:

```powershell
conda create -n msense01 --override-channels -c conda-forge python=3.8 pip -y
conda activate msense01
python -m pip install -e ".[dev]"
```

`environment.yml` registra la misma especificación (Python 3.8, conda-forge, instalación editable con dependencias de desarrollo).

## Ejecutar la vista en planta de BH Data

```powershell
conda activate msense01
python -m msense01 "src\MTL New Hire Coding Exercise.xlsx" --out bh_plan_view.html
```

Esto escribe un archivo HTML interactivo e imprime su ruta completa. Ábralo en el navegador. Plotly.js se carga desde un CDN, así que el navegador necesita acceso a internet.

## Pruebas

```powershell
python -m pytest
```
