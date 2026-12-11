"""Carga las hojas del libro de nuevo personal y grafica los datos de BH Data."""

from typing import Dict, Union
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

SHEET_NAMES = ("Bucket Data", "BH Data", "Column Descriptions")

# Columnas de ley que la vista en planta puede colorear: etiqueta del menú -> columna.
GRADE_COLUMNS = {"Cu (bh_cu_%)": "bh_cu_%", "Mo (bh_mo_%)": "bh_mo_%"}

# Leyenda (título de la barra de colores) para cada columna de ley.
GRADE_LEGENDS = {
    "bh_cu_%": "bh_cu_%: Copper % for the blasthole<br>from laboratory assay",
    "bh_mo_%": "bh_mo_%: Molybdenum % for the blasthole<br>from laboratory assay",
}


def load_sheets(path: Union[str, Path]) -> Dict[str, pd.DataFrame]:
    """Lee las hojas Bucket Data, BH Data y Column Descriptions.

    Devuelve un diccionario indexado por el nombre de la hoja. Lanza ValueError
    si el libro no tiene alguna de las hojas (pandas indica cuál).
    """
    return pd.read_excel(path, sheet_name=list(SHEET_NAMES))


def build_bh_plan_view(bh: pd.DataFrame) -> go.Figure:
    """Vista en planta (x_coord, y_coord) de BH Data, una traza por banco.

    Los puntos se colorean por ley de Cu (bh_cu_%) por defecto. El menú Grade
    cambia a Mo (bh_mo_%); los pozos sin valor de Mo quedan sin color en modo Mo.
    El menú Bench muestra un banco a la vez. Al pasar el cursor se muestran los
    valores completos de blasthole_ref_no, blasthole_pattern, x_coord, y_coord,
    z_coord, bh_cu_% y bh_mo_%.
    """
    benches = sorted(bh["bench"].unique())

    fig = go.Figure()
    for bench in benches:
        sub = bh[bh["bench"] == bench]
        fig.add_trace(
            go.Scatter(
                x=sub["x_coord"],
                y=sub["y_coord"],
                mode="markers",
                name=f"Bench {bench}",
                marker=dict(
                    size=5,
                    color=sub["bh_cu_%"],
                    # Ley baja en rojo, ley alta en azul (tanto Cu como Mo).
                    colorscale=[[0, "red"], [1, "blue"]],
                    colorbar=dict(title=GRADE_LEGENDS["bh_cu_%"]),
                    showscale=True,
                ),
                customdata=sub[
                    ["blasthole_ref_no", "blasthole_pattern", "z_coord", "bh_cu_%", "bh_mo_%"]
                ],
                hovertemplate=(
                    "blasthole_ref_no=%{customdata[0]}"
                    "<br>blasthole_pattern=%{customdata[1]}"
                    "<br>x_coord=%{x}<br>y_coord=%{y}<br>z_coord=%{customdata[2]}"
                    "<br>bh_cu_%=%{customdata[3]}<br>bh_mo_%=%{customdata[4]}"
                    "<extra></extra>"
                ),
            )
        )

    # Menú Grade: recolorea todas las trazas con la columna elegida.
    grade_buttons = []
    for label, column in GRADE_COLUMNS.items():
        colors = [bh[bh["bench"] == bench][column].tolist() for bench in benches]
        grade_buttons.append(
            dict(
                label=label,
                method="restyle",
                args=[{"marker.color": colors, "marker.colorbar.title": GRADE_LEGENDS[column]}],
            )
        )

    # Menú Bench: muestra un banco a la vez.
    bench_buttons = []
    for i, bench in enumerate(benches):
        visible = [j == i for j in range(len(benches))]
        bench_buttons.append(
            dict(label=f"Bench {bench}", method="update", args=[{"visible": visible}])
        )

    fig.update_layout(
        template="plotly_white",
        title="BH Data plan view (x_coord, y_coord) by bench",
        # El formato "d" muestra los números enteros completos (84000, no 84k).
        xaxis=dict(title="x_coord", tickformat="d", scaleanchor="y", scaleratio=1),
        yaxis=dict(title="y_coord", tickformat="d"),
        height=700,
        updatemenus=[
            dict(
                type="dropdown",
                x=0.0,
                y=1.15,
                xanchor="left",
                buttons=grade_buttons,
                showactive=True,
            ),
            dict(
                type="dropdown",
                x=0.45,
                y=1.15,
                xanchor="left",
                buttons=bench_buttons,
                showactive=True,
            ),
        ],
        annotations=[
            dict(text="Grade:", x=0.0, y=1.19, xref="paper", yref="paper", showarrow=False, xanchor="left"),
            dict(text="Bench:", x=0.45, y=1.19, xref="paper", yref="paper", showarrow=False, xanchor="left"),
        ],
    )
    return fig
