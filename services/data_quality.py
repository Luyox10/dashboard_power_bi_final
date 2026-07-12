"""
services/data_quality.py
Genera un reporte completo de calidad comparando df_original vs df_clean.
Todas las funciones son puras (no modifican el DataFrame).
"""

import pandas as pd
import numpy as np
from services.data_loader import load_original, load_data, get_load_meta
from utils.data_cleaning import get_cleaning_log


# ── Validaciones individuales ─────────────────────────────────────────────────

def check_shape(df_orig: pd.DataFrame, df_clean: pd.DataFrame) -> dict:
    return {
        "titulo": "Dimensiones del dataset",
        "original": f"{len(df_orig):,} filas × {len(df_orig.columns)} columnas",
        "limpio":   f"{len(df_clean):,} filas × {len(df_clean.columns)} columnas",
        "diff_filas": len(df_orig) - len(df_clean),
        "diff_cols":  len(df_orig.columns) - len(df_clean.columns),
    }


def check_nulls(df: pd.DataFrame) -> pd.DataFrame:
    """Devuelve tabla con conteo y % de nulos por columna (solo cols con nulos)."""
    null_counts = df.isnull().sum()
    null_pct = (null_counts / len(df) * 100).round(2)
    result = pd.DataFrame({
        "Columna": null_counts.index,
        "Nulos": null_counts.values,
        "% Nulos": null_pct.values,
    })
    return result[result["Nulos"] > 0].sort_values("Nulos", ascending=False).reset_index(drop=True)


def check_duplicates(df: pd.DataFrame) -> dict:
    n_dupes = int(df.duplicated().sum())
    return {
        "total": n_dupes,
        "porcentaje": round(n_dupes / len(df) * 100, 3) if len(df) > 0 else 0,
    }


def check_dtypes(df: pd.DataFrame) -> pd.DataFrame:
    """Tabla con tipo de dato por columna."""
    return pd.DataFrame({
        "Columna": df.columns,
        "Tipo": [str(t) for t in df.dtypes],
        "No Nulos": df.count().values,
        "Únicos": [df[c].nunique() for c in df.columns],
    })


def check_invalid_coordinates(df: pd.DataFrame) -> dict:
    result = {"lat_invalidas": 0, "lon_invalidas": 0, "sin_coordenadas": 0}
    if "Latitud" in df.columns:
        lat = pd.to_numeric(
            df["Latitud"].astype(str).str.replace(",", ".", regex=False),
            errors="coerce",
        )
        result["lat_invalidas"] = int((lat.notna() & ~lat.between(24, 50)).sum())
    if "Longitud" in df.columns:
        lon = pd.to_numeric(
            df["Longitud"].astype(str).str.replace(",", ".", regex=False),
            errors="coerce",
        )
        result["lon_invalidas"] = int((lon.notna() & ~lon.between(-130, -60)).sum())
    if "Latitud" in df.columns and "Longitud" in df.columns:
        result["sin_coordenadas"] = int(
            df[["Latitud", "Longitud"]].isna().any(axis=1).sum()
        )
    return result


def check_invalid_hours(df: pd.DataFrame) -> dict:
    if "Hora" not in df.columns:
        return {"invalidas": 0, "nulas": 0}
    hora_num = pd.to_numeric(df["Hora"].astype(str).str.strip(), errors="coerce")
    invalidas = int((hora_num.notna() & ~hora_num.between(0, 23)).sum())
    nulas = int(hora_num.isna().sum())
    return {"invalidas": invalidas, "nulas": nulas}


def check_invalid_months(df: pd.DataFrame) -> dict:
    col = "Mes Num" if "Mes Num" in df.columns else "Mes"
    if col not in df.columns:
        return {"invalidas": 0}
    mes_num = pd.to_numeric(df[col].astype(str).str.strip(), errors="coerce")
    invalidas = int((mes_num.notna() & ~mes_num.between(1, 12)).sum())
    return {"invalidas": invalidas}


def check_negative_values(df: pd.DataFrame) -> pd.DataFrame:
    """Tabla con columnas numéricas que contienen negativos."""
    rows = []
    for col in df.select_dtypes(include=[np.number]).columns:
        n = int((df[col] < 0).sum())
        if n > 0:
            rows.append({"Columna": col, "Valores negativos": n})
    return pd.DataFrame(rows) if rows else pd.DataFrame(columns=["Columna", "Valores negativos"])


def check_empty_columns(df: pd.DataFrame) -> list[str]:
    """Lista de columnas completamente vacías (100% nulas)."""
    return [c for c in df.columns if df[c].isna().all()]


def check_column_names(df: pd.DataFrame) -> dict:
    """Estadísticas sobre nombres de columnas."""
    cols = list(df.columns)
    unnamed = [c for c in cols if str(c).startswith("Unnamed")]
    return {
        "total": len(cols),
        "sin_nombre": len(unnamed),
        "lista_sin_nombre": unnamed,
        "todas": cols,
    }


# ── Reporte completo ──────────────────────────────────────────────────────────

def full_quality_report() -> dict:
    """
    Genera el reporte completo de calidad comparando df_original y df_clean.
    Retorna un dict estructurado listo para renderizar en la UI.
    """
    df_orig  = load_original()
    df_clean = load_data()
    meta     = get_load_meta()
    clean_log = get_cleaning_log()

    return {
        "meta":           meta,
        "shape":          check_shape(df_orig, df_clean),
        "nulls_orig":     check_nulls(df_orig),
        "nulls_clean":    check_nulls(df_clean),
        "duplicates":     check_duplicates(df_orig),
        "dtypes":         check_dtypes(df_clean),
        "coordinates":    check_invalid_coordinates(df_orig),
        "hours":          check_invalid_hours(df_orig),
        "months":         check_invalid_months(df_orig),
        "negatives":      check_negative_values(df_orig),
        "empty_cols":     check_empty_columns(df_orig),
        "col_names":      check_column_names(df_orig),
        "cleaning_log":   clean_log,
    }
