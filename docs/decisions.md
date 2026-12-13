# Decisiones

De la más reciente a la más antigua.

## 2026-12-12 — Preparación del despliegue público en Cloudflare Pages

- Se documenta el despliegue en `docs/deployment.md`: revisiones previas (repositorio privado, sin secretos versionados, sin reglas de Access), pasos para generar y subir el informe, y cómo retirarlo.
- El libro (`*.xlsx`), `msense01_report.html` y la caché `.wrangler/` se ignoran en `.gitignore`, para que un `git add .` no los suba.
- El sitio público incluye los datos del libro. El documento lo advierte y pide confirmar que la empresa lo permite.

## 2026-12-12 — Diagrama de flujo de la generación del informe

- `docs/workflow.md` tiene un diagrama Mermaid de cómo el libro de Excel pasa por `msense01.__main__` hasta el HTML final. Se actualiza en el mismo PR que cambie esa cadena.

## 2026-12-12 — Orden de pestañas y nombre "Bucket Data 3D view"

- El orden de las pestañas es Exploratory Analysis, BH plan view y Bucket Data 3D view. Exploratory Analysis se abre primero.
- La pestaña de la vista 3D se llama "Bucket Data 3D view" en la barra y en el título de la sección.

## 2026-12-12 — Vista por defecto desde arriba y leyenda de cugrade

- La pestaña Bucket Data plan view abre en vista desde arriba, con el origen de los ejes (mínimo x, mínimo y) en la esquina inferior izquierda. El usuario puede girar el gráfico.
- La barra de colores se titula "cugrade:" más la descripción de la hoja Column Descriptions ("SS predicted copper grade"), igual que las leyendas de la vista BH. Si la hoja no tiene descripción, queda sólo "cugrade".

## 2026-12-12 — Pestaña Bucket Data plan view (vista 3D)

- La página tiene una tercera pestaña, "Bucket Data plan view", con un gráfico 3D de Bucket Data que usa x_coord, y_coord y z_coord. Los puntos se colorean por cugrade con la misma escala roja a azul de la vista BH, fija de 0 a 1.0.
- Los filtros de Shovel, Day, cugrade y mograde se aplican en el navegador sobre arreglos incrustados en la página, así que cambiar un filtro no necesita servidor. Los mínimos y máximos de cugrade y mograde empiezan con el rango de los datos.
- `msense01.bucket_plan.build_bucket_plan_payload` quita las filas sin coordenadas o sin ley. Guarda las coordenadas completas, sin redondear, para que los filtros cuadren con el libro. Las fechas vacías aparecen como "(no day)".
- La página pesa más porque incrusta las 72.151 filas de Bucket Data. Se aceptó este costo para no necesitar un servidor.
- Las coordenadas x y y se muestran como números enteros en el tooltip y z_coord con dos decimales, según lo pedido.

## 2026-12-11 — Descripciones de columnas en Exploratory Analysis

- La hoja Column Descriptions se carga con `msense01.eda.load_descriptions` y la descripción de la columna elegida se muestra bajo el menú Column, en la sección Mean by shovel.
- La descripción se escribe con `textContent`, no como HTML, para que el texto de la hoja no pueda inyectar código en la página.
- Si una columna no tiene descripción en la hoja, la página muestra "No description in the Column Descriptions sheet."

## 2026-12-11 — Página con pestañas: BH plan view y Exploratory Analysis

- `python -m msense01` ahora escribe una sola página HTML con dos pestañas. La pestaña "BH plan view" muestra la vista en planta de BH Data; la pestaña "Exploratory Analysis" muestra estadísticas de Bucket Data con filtros por shovel y por día.
- `msense01.eda.build_eda_payload(bucket)` precalcula las estadísticas para cada combinación de shovel y día (con las opciones "All") y guarda sólo las combinaciones con datos. Esto mantiene el HTML liviano frente a una tabla por combinación.
- plotly.js se incrusta en el archivo, para que la página funcione sin internet. Así todas las gráficas usan la misma versión de la librería.
- Se descarta itables para esta tabla: con 528 combinaciones el archivo sería demasiado grande. Por eso la tabla no tiene orden ni búsqueda por ahora.

## 2026-12-11 — Punto de entrada por línea de comandos

- `python -m msense01 WORKBOOK [--out PATH]` lee la hoja BH Data y escribe la vista en planta como HTML independiente. La salida por defecto es `bh_plan_view.html` en la carpeta actual.
- La ruta del libro es un argumento obligatorio, porque el libro no está en git y no forma parte del repositorio.

## 2026-12-11 — Leyendas de la vista en planta y ejes con números completos

- Los títulos de la barra de colores describen cada ley: `bh_cu_%` como Copper % y `bh_mo_%` como Molybdenum %, ambos a partir del ensayo de laboratorio del pozo.
- Las marcas de los ejes usan `tickformat="d"` de plotly, así las coordenadas se leen 84000 y no 84k.

## 2026-12-11 — Vista en planta de BH Data construida con plotly

- `msense01.data.build_bh_plan_view(bh)` devuelve una figura de plotly: x_coord contra y_coord, una traza por banco, coloreada por Cu (`bh_cu_%`), con un menú desplegable para cambiar a Mo (`bh_mo_%`). El menú Bench muestra un banco a la vez, sin la opción "All benches".
- Al pasar el cursor se muestran los valores completos (sin redondeo) de blasthole_ref_no, blasthole_pattern, x_coord, y_coord, z_coord, bh_cu_% y bh_mo_%.
- Esta rama parte de `feat/data-loader` (PR #6), que agrega `data.py`. Hasta que #6 se fusione, el diff del PR incluye su commit.

## 2026-12-11 — El cargador del libro recibe una ruta y no está atado al archivo

- `msense01.data.load_sheets(path)` lee las tres hojas en un diccionario de DataFrames. La ruta es un argumento, no un valor por defecto, porque el libro no está en git y CI no lo tiene.
- Las pruebas construyen un libro pequeño en una carpeta temporal, así que corren en CI sin los datos reales.

## 2026-12-11 — openpyxl como dependencia de ejecución

- `openpyxl>=3.1,<3.2` (3.1.5 instalado). pandas lo necesita para leer archivos `.xlsx`. Sus metadatos declaran `Requires-Python >=3.8`.
- Esta rama parte de `deps/plotly` (PR #4), que parte de `deps/numpy-pandas` (PR #3). Hasta que #3 y #4 se fusionen, el diff del PR incluye sus commits.

## 2026-12-11 — plotly como dependencia de ejecución

- `plotly>=7.1,<8` (7.1.0 instalado). Sus metadatos declaran `Requires-Python >=3.8`, así que soporta la versión objetivo del proyecto.
- Los gráficos se pueden exportar como HTML independiente (`write_html`). Cloudflare Pages puede alojar esos archivos, pero no aplicaciones Dash. El despliegue queda pendiente.
- Esta rama parte de `deps/numpy-pandas` (PR #3). Su PR incluirá el commit de numpy/pandas hasta que #3 se fusione.

## 2026-12-11 — numpy y pandas como dependencias de ejecución

- Fijados a las versiones más nuevas que soportan Python 3.8: `numpy>=1.24,<1.25` (1.24.4) y `pandas>=2.0,<2.1` (2.0.3). Las versiones nuevas dejaron de soportar Python 3.8.

## 2026-12-11 — Diagramas de flujo en Mermaid dentro de Markdown, sin paquete de Python

- Los diagramas son bloques de código Mermaid en `docs/workflow.md`. GitHub los renderiza de forma nativa, así que no se agrega ninguna biblioteca de Python (como `mermaid-py`) ni herramientas de Node.
- El renderizado no se verificó localmente; se verifica en la página del PR de GitHub.

## 2026-12-11 — Estructura base del proyecto Python 3.8

- Versión objetivo de Python 3.8 (`requires-python = ">=3.8,<3.9"`). Se instaló Python 3.8.10 con winget para verificar.
- Estructura `src/` con setuptools; pytest como única dependencia de desarrollo.
- No se trajo ninguna especificación ni PRD de proyectos anteriores. `docs/spec.md` aún no está escrito: se escribirá a partir del diseño acordado una vez definido el propósito del proyecto.
- El archivo existente `src/MTL New Hire Coding Exercise.xlsx` no fue modificado.
