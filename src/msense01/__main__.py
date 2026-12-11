"""Punto de entrada por línea de comandos: python -m msense01 WORKBOOK [--out PATH].

Lee la hoja BH Data del libro y escribe la vista en planta como un archivo HTML
independiente (plotly.js se carga desde un CDN).
"""

import argparse
from pathlib import Path
from typing import List, Optional

from msense01.data import build_bh_plan_view, load_sheets

DEFAULT_OUT = "bh_plan_view.html"


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m msense01",
        description="Write the BH Data plan view (x_coord, y_coord by bench) as HTML.",
    )
    parser.add_argument("workbook", type=Path, help="path to the .xlsx workbook")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(DEFAULT_OUT),
        help=f"output HTML file (default: {DEFAULT_OUT})",
    )
    args = parser.parse_args(argv)

    sheets = load_sheets(args.workbook)
    fig = build_bh_plan_view(sheets["BH Data"])
    fig.write_html(str(args.out), include_plotlyjs="cdn")
    print(args.out.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
