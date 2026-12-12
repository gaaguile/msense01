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

## Generar la página web (Exploratory Analysis, BH plan view y Bucket Data 3D view)

```powershell
conda activate msense01
python -m msense01 "src\MTL New Hire Coding Exercise.xlsx" --out msense01_report.html
```

Esto escribe una página HTML con tres pestañas, en este orden, e imprime su ruta completa:

- **Exploratory Analysis** (la que se abre primero): estadísticas de Bucket Data con filtros por shovel y por día, y un gráfico de medias por shovel.
- **BH plan view:** vista en planta de BH Data (x_coord contra y_coord) por banco, coloreada por ley de Cu o Mo.
- **Bucket Data 3D view:** vista 3D de Bucket Data (x_coord, y_coord, z_coord) coloreada por cugrade, con filtros por shovel, día, cugrade y mograde.

Ábrala en el navegador. plotly.js va incrustado en el archivo, así que no necesita conexión a internet. El archivo pesa varios MB, según las filas de Bucket Data.

## Pruebas

```powershell
python -m pytest
```
