"""Punto de entrada por línea de comandos: python -m msense01 WORKBOOK [--out PATH].

Lee el libro y escribe una página HTML independiente con tres pestañas, en este
orden: Exploratory Analysis (análisis exploratorio de Bucket Data), BH plan view
(vista en planta de BH Data) y Bucket Data 3D view (vista 3D de Bucket Data).
"""

import argparse
from pathlib import Path
from typing import List, Optional

from msense01.bucket_plan import build_bucket_plan_payload
from msense01.data import build_bh_plan_view, load_sheets
from msense01.eda import build_eda_payload, load_descriptions
from msense01.page import build_report_page

DEFAULT_OUT = "msense01_report.html"


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m msense01",
        description="Write the BH plan view and Exploratory Analysis as one HTML page.",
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
    bh_figure = build_bh_plan_view(sheets["BH Data"])
    descriptions = load_descriptions(sheets["Column Descriptions"])
    eda_payload = build_eda_payload(sheets["Bucket Data"], descriptions)
    bucket_payload = build_bucket_plan_payload(sheets["Bucket Data"], descriptions)
    page = build_report_page(bh_figure, eda_payload, bucket_payload)
    args.out.write_text(page, encoding="utf-8")
    print(args.out.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
