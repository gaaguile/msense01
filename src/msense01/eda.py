"""Análisis exploratorio de Bucket Data: estadísticas por shovel y por día."""

from typing import Any, Dict, List, Optional

import pandas as pd

# Identificadores y posición, no mediciones de ley.
EXCLUDED_COLUMNS = {"run_id", "x_coord", "y_coord", "z_coord", "bench", "valid_bh_num"}


def _round(value: Any) -> Optional[float]:
    """Redondea a 4 decimales; devuelve None si el valor falta."""
    return None if pd.isna(value) else round(float(value), 4)


def _stat(series: pd.Series, name: str) -> Optional[float]:
    """Calcula un estadístico; si la columna no tiene datos, devuelve None sin advertencias."""
    if series.count() == 0:
        return None
    return _round(getattr(series, name)())


def _stats_rows(frame: pd.DataFrame, columns: List[str]) -> List[list]:
    """Una fila por columna: nombre, count, mean, std, min, median, max, missing."""
    rows = []
    for col in columns:
        s = frame[col]
        rows.append([
            col,
            int(s.count()),
            _stat(s, "mean"),
            _stat(s, "std"),
            _stat(s, "min"),
            _stat(s, "median"),
            _stat(s, "max"),
            int(s.isna().sum()),
        ])
    return rows


def load_descriptions(sheet: pd.DataFrame) -> Dict[str, str]:
    """Convierte la hoja Column Descriptions en {nombre de columna: descripción}."""
    return {
        str(title).strip(): str(text).strip()
        for title, text in zip(sheet["Column Title"], sheet["Description"])
        if pd.notna(title) and pd.notna(text)
    }


def build_eda_payload(
    bucket: pd.DataFrame, descriptions: Optional[Dict[str, str]] = None
) -> Dict[str, Any]:
    """Prepara los datos del análisis exploratorio para la página web.

    Calcula las estadísticas para cada combinación de shovel y día (incluidas
    las opciones "All") y las medias por shovel para cada día. Las combinaciones
    sin datos se omiten. Las descripciones (de la hoja Column Descriptions) se
    incluyen para mostrarlas junto a la columna elegida.
    """
    frame = bucket.copy()
    frame["day_key"] = pd.to_datetime(frame["day"]).dt.strftime("%Y-%m-%d")
    columns = [c for c in frame.select_dtypes("number").columns if c not in EXCLUDED_COLUMNS]
    shovels = sorted(frame["shovel"].unique())
    days = sorted(frame["day_key"].unique())

    stats: Dict[str, List[list]] = {}
    means: Dict[str, Dict[str, Dict[str, Optional[float]]]] = {}
    for shovel in ["All"] + shovels:
        for day in ["All"] + days:
            mask = pd.Series(True, index=frame.index)
            if shovel != "All":
                mask &= frame["shovel"] == shovel
            if day != "All":
                mask &= frame["day_key"] == day
            subset = frame[mask]
            if subset.empty:
                continue
            stats[f"{shovel}|{day}"] = _stats_rows(subset, columns)
            means.setdefault(day, {})[shovel] = {c: _stat(subset[c], "mean") for c in columns}

    return {
        "shovels": ["All"] + shovels,
        "days": ["All"] + days,
        "columns": columns,
        "descriptions": {c: descriptions[c] for c in columns if descriptions and c in descriptions},
        "stats": stats,
        "means": means,
    }
