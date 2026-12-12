"""Datos para la pestaña Bucket Data plan view (vista 3D de Bucket Data).

Cada fila de Bucket Data es un punto con x_coord, y_coord y z_coord. El color
es cugrade (rojo bajo, azul alto, escala fija de 0 a 1.0). Los filtros de
Shovel, Day, cugrade y mograde se aplican en el navegador, sobre estos arreglos.
"""

from typing import Any, Dict

from typing import Dict, Optional

import pandas as pd

NO_DAY = "(no day)"


def build_bucket_plan_payload(
    bucket: pd.DataFrame, descriptions: Optional[Dict[str, str]] = None
) -> Dict[str, Any]:
    """Arma los arreglos que usa la pestaña Bucket Data plan view.

    Quita las filas sin coordenadas, shovel o cugrade o mograde. Los puntos
    guardan x, y, z, cugrade y mograde; shovel y day van como índices sobre las
    listas ordenadas `shovels` y `days`. Las coordenadas se guardan completas
    (sin redondear) para que los filtros coincidan con los datos del libro.

    `cuLegend` es el título de la barra de colores: "cugrade:" más la
    descripción de la hoja Column Descriptions, si existe.
    """
    descriptions = descriptions or {}
    text = descriptions.get("cugrade")
    cu_legend = "cugrade:<br>" + text if text else "cugrade"

    required = ["x_coord", "y_coord", "z_coord", "shovel", "cugrade", "mograde"]
    df = bucket.dropna(subset=required).copy()
    df["day"] = df["day"].astype(str).str[:10].where(df["day"].notna(), NO_DAY)

    shovels = sorted(df["shovel"].astype(str).unique())
    days = sorted(df["day"].unique())
    shovel_idx = {s: i for i, s in enumerate(shovels)}
    day_idx = {d: i for i, d in enumerate(days)}

    return {
        "x": df["x_coord"].tolist(),
        "y": df["y_coord"].tolist(),
        "z": df["z_coord"].tolist(),
        "cu": df["cugrade"].tolist(),
        "mo": df["mograde"].tolist(),
        "s": df["shovel"].astype(str).map(shovel_idx).tolist(),
        "d": df["day"].map(day_idx).tolist(),
        "shovels": shovels,
        "days": days,
        "cuMin": float(df["cugrade"].min()),
        "cuMax": float(df["cugrade"].max()),
        "moMin": float(df["mograde"].min()),
        "moMax": float(df["mograde"].max()),
        "cuLegend": cu_legend,
    }
