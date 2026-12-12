"""Página web con tres pestañas: vista en planta de BH Data, análisis exploratorio
y vista 3D de Bucket Data."""

import json
from typing import Any, Dict

import plotly.graph_objects as go
from plotly.offline import get_plotlyjs

# Marcadores que se reemplazan en la plantilla. plotly.js va al final porque
# es el texto más largo y no debe alterar los demás reemplazos.
_BH_PLACEHOLDER = "__BH_PLAN_VIEW__"
_DATA_PLACEHOLDER = "__EDA_DATA__"
_BUCKET_PLACEHOLDER = "__BUCKET_PLAN_DATA__"
_PLOTLY_PLACEHOLDER = "__PLOTLY_JS__"

_TEMPLATE = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<title>msense01 - Exploratory Analysis, BH plan view and Bucket Data 3D view</title>
<script>__PLOTLY_JS__</script>
<style>
 body { font-family: "IBM Plex Mono", Consolas, monospace; margin: 0; color: #111; }
 header { border-bottom: 1px solid #111; padding: 12px 24px 0; }
 h1 { font-size: 16px; font-weight: 600; margin: 0 0 8px; }
 nav button { font-family: inherit; font-size: 13px; background: none; border: 0;
              border-bottom: 3px solid transparent; padding: 6px 14px; cursor: pointer; }
 nav button.active { border-bottom-color: #1f4e9c; color: #1f4e9c; font-weight: 600; }
 main { padding: 16px 24px; }
 section.tab { display: none; }
 section.tab.active { display: block; }
 h2 { font-size: 14px; margin: 24px 0 8px; }
 select { font-family: inherit; padding: 4px; margin-right: 16px; }
 table { border-collapse: collapse; font-size: 12px; margin-top: 12px; }
 th, td { border-bottom: 1px solid #ccc; padding: 4px 10px; text-align: right; }
 th:first-child, td:first-child { text-align: left; }
 th { border-bottom: 2px solid #111; }
 .note { font-size: 12px; color: #555; }
</style>
</head><body>
<header>
 <h1>msense01</h1>
 <nav>
  <button class="active" data-tab="eda">Exploratory Analysis</button>
  <button data-tab="bh">BH plan view</button>
  <button data-tab="bucket">Bucket Data 3D view</button>
 </nav>
</header>
<main>
 <section class="tab" id="tab-bh">
  __BH_PLAN_VIEW__
 </section>
 <section class="tab active" id="tab-eda">
  <h2>Exploratory Analysis: Bucket Data</h2>
  <label>Shovel: <select id="shovel"></select></label>
  <label>Day: <select id="day"></select></label>
  <p class="note" id="count"></p>
  <table id="stats"></table>
  <h2>Mean by shovel</h2>
  <label>Column: <select id="column"></select></label>
  <p class="note" id="col-desc"></p>
  <div id="eda-chart" style="height:420px"></div>
 </section>
 <section class="tab" id="tab-bucket">
  <h2>Bucket Data 3D view (x_coord, y_coord, z_coord)</h2>
  <label>Shovel: <select id="bp-shovel"></select></label>
  <label>Day: <select id="bp-day"></select></label>
  <label>cugrade: <input id="bp-cu-min" type="number" step="0.001"> to <input id="bp-cu-max" type="number" step="0.001"></label>
  <label>mograde: <input id="bp-mo-min" type="number" step="0.0001"> to <input id="bp-mo-max" type="number" step="0.0001"></label>
  <p class="note" id="bp-count"></p>
  <div id="bp-plot" style="height:640px"></div>
 </section>
</main>
<script>
const EDA = __EDA_DATA__;
const BP = __BUCKET_PLAN_DATA__;

// Pestañas: muestra la sección elegida y ajusta los gráficos a su nuevo tamaño.
document.querySelectorAll("nav button").forEach(btn => {
  btn.addEventListener("click", () => {
    document.querySelectorAll("nav button").forEach(b => b.classList.toggle("active", b === btn));
    document.querySelectorAll("section.tab").forEach(s => s.classList.toggle("active", s.id === "tab-" + btn.dataset.tab));
    window.dispatchEvent(new Event("resize"));
  });
});

const SHOVEL_SEL = document.getElementById("shovel");
const DAY_SEL = document.getElementById("day");
const COL_SEL = document.getElementById("column");

function fill(sel, values, initial) {
  values.forEach(v => {
    const o = document.createElement("option");
    o.value = v; o.textContent = v; sel.appendChild(o);
  });
  sel.value = initial;
}
fill(SHOVEL_SEL, EDA.shovels, "All");
fill(DAY_SEL, EDA.days, "All");
fill(COL_SEL, EDA.columns, EDA.columns[0]);

const HEAD = ["column", "count", "mean", "std", "min", "median", "max", "missing"];
const cell = v => (v === null ? "" : v);

function renderTable() {
  const key = SHOVEL_SEL.value + "|" + DAY_SEL.value;
  const rows = EDA.stats[key] || [];
  let html = "<tr>" + HEAD.map(h => "<th>" + h + "</th>").join("") + "</tr>";
  rows.forEach(r => { html += "<tr>" + r.map(v => "<td>" + cell(v) + "</td>").join("") + "</tr>"; });
  document.getElementById("stats").innerHTML = html;
  document.getElementById("count").textContent =
    "Shovel: " + SHOVEL_SEL.value + " · Day: " + DAY_SEL.value + " · " + rows.length + " columns";
}

function renderChart() {
  const day = DAY_SEL.value;
  const col = COL_SEL.value;
  const shovels = EDA.shovels.filter(s => s !== "All");
  const y = shovels.map(s => {
    const m = (EDA.means[day] || {})[s];
    return m ? m[col] : null;
  });
  Plotly.react("eda-chart", [{ type: "bar", x: shovels, y: y, marker: { color: "#1f4e9c" } }], {
    template: "plotly_white",
    title: "Mean of " + col + " by shovel (" + day + ")",
    xaxis: { title: "shovel" },
    yaxis: { title: "mean" },
    margin: { t: 50 }
  }, { responsive: true });
}

// Descripción de la columna elegida (hoja Column Descriptions). textContent evita inyectar HTML.
function renderDescription() {
  const text = (EDA.descriptions || {})[COL_SEL.value];
  document.getElementById("col-desc").textContent =
    "Description: " + (text || "No description in the Column Descriptions sheet.");
}

function renderAll() { renderTable(); renderChart(); }
SHOVEL_SEL.addEventListener("change", renderAll);
DAY_SEL.addEventListener("change", renderAll);
COL_SEL.addEventListener("change", () => { renderChart(); renderDescription(); });
renderAll();
renderDescription();

// Bucket Data 3D view: los filtros se aplican en el navegador sobre los arreglos BP.
const BP_SHOVEL = document.getElementById("bp-shovel");
const BP_DAY = document.getElementById("bp-day");
const BP_CU_MIN = document.getElementById("bp-cu-min");
const BP_CU_MAX = document.getElementById("bp-cu-max");
const BP_MO_MIN = document.getElementById("bp-mo-min");
const BP_MO_MAX = document.getElementById("bp-mo-max");

BP_SHOVEL.add(new Option("All", -1));
BP.shovels.forEach((s, i) => BP_SHOVEL.add(new Option(s, i)));
BP_DAY.add(new Option("All", -1));
BP.days.forEach((d, i) => BP_DAY.add(new Option(d, i)));
BP_CU_MIN.value = BP.cuMin; BP_CU_MAX.value = BP.cuMax;
BP_MO_MIN.value = BP.moMin; BP_MO_MAX.value = BP.moMax;

function renderBucket() {
  const sv = Number(BP_SHOVEL.value);
  const dv = Number(BP_DAY.value);
  const cuLo = Number(BP_CU_MIN.value), cuHi = Number(BP_CU_MAX.value);
  const moLo = Number(BP_MO_MIN.value), moHi = Number(BP_MO_MAX.value);
  const x = [], y = [], z = [], cu = [], mo = [];
  for (let i = 0; i < BP.x.length; i++) {
    if (sv >= 0 && BP.s[i] !== sv) continue;
    if (dv >= 0 && BP.d[i] !== dv) continue;
    if (BP.cu[i] < cuLo || BP.cu[i] > cuHi) continue;
    if (BP.mo[i] < moLo || BP.mo[i] > moHi) continue;
    x.push(BP.x[i]); y.push(BP.y[i]); z.push(BP.z[i]); cu.push(BP.cu[i]); mo.push(BP.mo[i]);
  }
  document.getElementById("bp-count").textContent = x.length.toLocaleString("en-US") + " buckets shown";
  Plotly.react("bp-plot", [{
    type: "scatter3d", mode: "markers", x: x, y: y, z: z,
    customdata: cu.map((c, i) => [c, mo[i]]),
    marker: { size: 2, color: cu, cmin: 0, cmax: 1.0, colorscale: [[0, "red"], [1, "blue"]], colorbar: { title: BP.cuLegend } },
    hovertemplate: "x_coord: %{x:.0f}<br>y_coord: %{y:.0f}<br>z_coord: %{z:.2f}<br>cugrade: %{customdata[0]:.3f}<br>mograde: %{customdata[1]:.3f}<extra></extra>"
  }], {
    margin: { l: 0, r: 0, t: 0, b: 0 },
    scene: {
      xaxis: { title: "x_coord", tickformat: "d" },
      yaxis: { title: "y_coord", tickformat: "d" },
      zaxis: { title: "z_coord", tickformat: "d" },
      aspectmode: "data",
      // Vista por defecto desde arriba: el origen de los ejes (mínimo x, mínimo y)
      // queda en la esquina inferior izquierda. El usuario puede girar el gráfico.
      camera: { eye: { x: 0, y: 0, z: 2.5 }, up: { x: 0, y: 1, z: 0 } }
    }
  }, { responsive: true });
}

[BP_SHOVEL, BP_DAY, BP_CU_MIN, BP_CU_MAX, BP_MO_MIN, BP_MO_MAX].forEach(el => el.addEventListener("change", renderBucket));
renderBucket();
</script>
</body></html>
"""


def build_report_page(
    bh_figure: go.Figure, eda_payload: Dict[str, Any], bucket_payload: Dict[str, Any]
) -> str:
    """Devuelve el HTML completo con las tres pestañas.

    plotly.js se incrusta en el archivo, así que la página funciona sin conexión.
    """
    bh_html = bh_figure.to_html(full_html=False, include_plotlyjs=False, div_id="bh-plan-view")
    # Evita que el texto de los datos cierre la etiqueta <script> antes de tiempo.
    data_json = json.dumps(eda_payload, separators=(",", ":")).replace("</", "<\\/")
    bucket_json = json.dumps(bucket_payload, separators=(",", ":")).replace("</", "<\\/")

    html = _TEMPLATE.replace(_BH_PLACEHOLDER, bh_html)
    html = html.replace(_DATA_PLACEHOLDER, data_json)
    html = html.replace(_BUCKET_PLACEHOLDER, bucket_json)
    html = html.replace(_PLOTLY_PLACEHOLDER, get_plotlyjs())
    return html
