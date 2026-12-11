"""Load the sheets used from the new-hire workbook, and plot the BH Data."""

from typing import Dict, Union
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

SHEET_NAMES = ("Bucket Data", "BH Data", "Column Descriptions")

# Grade columns the plan view can colour by: label shown in the dropdown -> column.
GRADE_COLUMNS = {"Cu (bh_cu_%)": "bh_cu_%", "Mo (bh_mo_%)": "bh_mo_%"}

# Legend (colour bar title) for each grade column.
GRADE_LEGENDS = {
    "bh_cu_%": "bh_cu_%: Copper % for the blasthole<br>from laboratory assay",
    "bh_mo_%": "bh_mo_%: Molybdenum % for the blasthole<br>from laboratory assay",
}


def load_sheets(path: Union[str, Path]) -> Dict[str, pd.DataFrame]:
    """Read the Bucket Data, BH Data and Column Descriptions sheets.

    Returns a dict keyed by sheet name. Raises ValueError if the workbook
    lacks one of the sheets (pandas reports which one).
    """
    return pd.read_excel(path, sheet_name=list(SHEET_NAMES))


def build_bh_plan_view(bh: pd.DataFrame) -> go.Figure:
    """Plan view (x_coord, y_coord) of BH Data, one trace per bench.

    Dots are coloured by Cu (bh_cu_%) by default. The Grade dropdown switches
    to Mo (bh_mo_%); blastholes with no Mo value have no colour in Mo mode.
    The Bench dropdown shows one bench at a time. Hover shows the full values
    of blasthole_ref_no, blasthole_pattern, x_coord, y_coord, z_coord, bh_cu_%
    and bh_mo_%.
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
                    # Lower grades red, higher grades blue (both Cu and Mo).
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

    # Grade dropdown: recolour every trace with the chosen column.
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

    # Bench dropdown: show one bench at a time.
    bench_buttons = []
    for i, bench in enumerate(benches):
        visible = [j == i for j in range(len(benches))]
        bench_buttons.append(
            dict(label=f"Bench {bench}", method="update", args=[{"visible": visible}])
        )

    fig.update_layout(
        template="plotly_white",
        title="BH Data plan view (x_coord, y_coord) by bench",
        # tickformat "d" prints whole numbers in full (84000, not 84k).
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
