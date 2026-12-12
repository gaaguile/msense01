"""Página web con dos pestañas: vista en planta de BH Data y análisis exploratorio."""

import json
from typing import Any, Dict

import plotly.graph_objects as go
from plotly.offline import get_plotlyjs

# Marcadores que se reemplazan en la plantilla. plotly.js va al final porque
# es el texto más largo y no debe alterar los demás reemplazos.
_BH_PLACEHOLDER = "__BH_PLAN_VIEW__"
_DATA_PLACEHOLDER = "__EDA_DATA__"
_PLOTLY_PLACEHOLDER = "__PLOTLY_JS__"

_TEMPLATE = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<title>msense01 - BH plan view and Exploratory Analysis</title>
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
  <button class="active" data-tab="bh">BH plan view</button>
  <button data-tab="eda">Exploratory Analysis</button>
 </nav>
</header>
<main>
 <section class="tab active" id="tab-bh">
  __BH_PLAN_VIEW__
 </section>
 <section class="tab" id="tab-eda">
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
</main>
<script>
const EDA = __EDA_DATA__;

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
</script>
</body></html>
"""


def build_report_page(bh_figure: go.Figure, eda_payload: Dict[str, Any]) -> str:
    """Devuelve el HTML completo con las pestañas BH plan view y Exploratory Analysis.

    plotly.js se incrusta en el archivo, así que la página funciona sin conexión.
    """
    bh_html = bh_figure.to_html(full_html=False, include_plotlyjs=False, div_id="bh-plan-view")
    # Evita que el texto de los datos cierre la etiqueta <script> antes de tiempo.
    data_json = json.dumps(eda_payload, separators=(",", ":")).replace("</", "<\\/")

    html = _TEMPLATE.replace(_BH_PLACEHOLDER, bh_html)
    html = html.replace(_DATA_PLACEHOLDER, data_json)
    html = html.replace(_PLOTLY_PLACEHOLDER, get_plotlyjs())
    return html
