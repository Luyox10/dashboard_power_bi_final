"""
utils/data_cleaning.py
Pipeline de limpieza y normalización del DataFrame de accidentes.
No modifica el CSV original; opera en memoria.
Registra un log de cada transformación para el panel de calidad.
"""

import pandas as pd
import numpy as np

MONTH_ORDER = [
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
    "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
]
MONTH_NUM = {m: i + 1 for i, m in enumerate(MONTH_ORDER)}

DAY_NAMES = {
    1: "Lunes", 2: "Martes", 3: "Miércoles", 4: "Jueves",
    5: "Viernes", 6: "Sábado", 7: "Domingo",
}

# Renombrado de columnas problemáticas
_RENAME_MAP = {
    "Personas;Personas en Vehiculo": "Personas en Vehiculo",
    "Rural o Urbanoo": "Rural o Urbano",
}

# Almacena el log de la última limpieza
_last_cleaning_log: list[dict] = []


def get_cleaning_log() -> list[dict]:
    """Devuelve el log de la última llamada a clean_dataframe()."""
    return list(_last_cleaning_log)


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aplica el pipeline completo de limpieza sobre una copia del DataFrame.
    Registra cada paso en _last_cleaning_log.
    """
    global _last_cleaning_log
    log: list[dict] = []
    df = df.copy()
    start_rows = len(df)

    df, log = _step_rename_cols(df, log)
    df, log = _step_drop_empty_cols(df, log)
    df, log = _step_drop_unnamed(df, log)
    df, log = _step_drop_duplicates(df, log)
    df, log = _step_fix_lat_lon(df, log)
    df, log = _step_fix_hora(df, log)
    df, log = _step_fix_mes(df, log)
    df, log = _step_fix_dia(df, log)
    df, log = _step_fix_personas(df, log)
    df, log = _step_fix_negatives(df, log)

    log.append({
        "paso": "TOTAL",
        "descripcion": "Filas eliminadas en limpieza",
        "afectados": start_rows - len(df),
        "tipo": "info",
    })

    _last_cleaning_log = log
    return df


# ── Pasos individuales ────────────────────────────────────────────────────────

def _step_rename_cols(df, log):
    renamed = {k: v for k, v in _RENAME_MAP.items() if k in df.columns}
    if renamed:
        df = df.rename(columns=renamed)
        log.append({
            "paso": "Renombrado de columnas",
            "descripcion": f"Columnas renombradas: {list(renamed.keys())}",
            "afectados": len(renamed),
            "tipo": "fix",
        })
    return df, log


def _step_drop_empty_cols(df, log):
    empty = [c for c in df.columns if df[c].isna().all()]
    if empty:
        df = df.drop(columns=empty)
        log.append({
            "paso": "Columnas vacías eliminadas",
            "descripcion": f"{len(empty)} columna(s) completamente nulas: {empty}",
            "afectados": len(empty),
            "tipo": "warning",
        })
    return df, log


def _step_drop_unnamed(df, log):
    unnamed = [c for c in df.columns if str(c).startswith("Unnamed")]
    if unnamed:
        df = df.drop(columns=unnamed)
        log.append({
            "paso": "Columnas sin nombre eliminadas",
            "descripcion": f"{len(unnamed)} columna(s) 'Unnamed': {unnamed}",
            "afectados": len(unnamed),
            "tipo": "warning",
        })
    return df, log


def _step_drop_duplicates(df, log):
    before = len(df)
    df = df.drop_duplicates()
    removed = before - len(df)
    log.append({
        "paso": "Duplicados eliminados",
        "descripcion": f"{removed} fila(s) duplicadas removidas",
        "afectados": removed,
        "tipo": "warning" if removed > 0 else "ok",
    })
    return df, log


def _step_fix_lat_lon(df, log):
    for col in ["Latitud", "Longitud"]:
        if col not in df.columns:
            continue
        df[col] = (
            df[col].astype(str)
            .str.replace(",", ".", regex=False)
            .pipe(pd.to_numeric, errors="coerce")
        )

    invalid_lat = invalid_lon = 0
    if "Latitud" in df.columns:
        mask = df["Latitud"].notna() & ~df["Latitud"].between(24, 50)
        invalid_lat = mask.sum()
        df.loc[mask, "Latitud"] = np.nan

    if "Longitud" in df.columns:
        mask = df["Longitud"].notna() & ~df["Longitud"].between(-130, -60)
        invalid_lon = mask.sum()
        df.loc[mask, "Longitud"] = np.nan

    log.append({
        "paso": "Coordenadas inválidas",
        "descripcion": (
            f"Latitudes fuera de [24–50]: {invalid_lat} → NaN  |  "
            f"Longitudes fuera de [-130–-60]: {invalid_lon} → NaN"
        ),
        "afectados": invalid_lat + invalid_lon,
        "tipo": "warning" if (invalid_lat + invalid_lon) > 0 else "ok",
    })
    return df, log


def _step_fix_hora(df, log):
    if "Hora" not in df.columns:
        return df, log
    df["Hora"] = pd.to_numeric(df["Hora"], errors="coerce")
    mask = df["Hora"].notna() & ~df["Hora"].between(0, 23)
    count = mask.sum()
    df.loc[mask, "Hora"] = np.nan
    log.append({
        "paso": "Horas fuera de rango [0–23]",
        "descripcion": f"{count} valor(es) inválidos en 'Hora' → NaN",
        "afectados": count,
        "tipo": "warning" if count > 0 else "ok",
    })
    return df, log


def _step_fix_mes(df, log):
    if "Nombre Mes" not in df.columns:
        return df, log
    df["Nombre Mes"] = df["Nombre Mes"].astype(str).str.strip().str.capitalize()
    df["Mes Num"] = df["Nombre Mes"].map(MONTH_NUM)
    if "Mes" in df.columns:
        mes_num_raw = pd.to_numeric(df["Mes"], errors="coerce")
        df["Mes Num"] = df["Mes Num"].fillna(mes_num_raw)
    invalid = df["Mes Num"].notna() & ~df["Mes Num"].between(1, 12)
    count = int(invalid.sum())
    df.loc[invalid, "Mes Num"] = np.nan
    log.append({
        "paso": "Meses fuera de rango [1–12]",
        "descripcion": f"{count} valor(es) inválidos en 'Mes Num' → NaN",
        "afectados": count,
        "tipo": "warning" if count > 0 else "ok",
    })
    return df, log


def _step_fix_dia(df, log):
    if "Nombre Dia" not in df.columns:
        return df, log
    df["Nombre Dia Texto"] = (
        pd.to_numeric(df["Nombre Dia"], errors="coerce").map(DAY_NAMES)
    )
    log.append({
        "paso": "Nombre de día derivado",
        "descripcion": "Columna 'Nombre Dia Texto' creada desde 'Nombre Dia' (1=Lunes…7=Domingo)",
        "afectados": df["Nombre Dia Texto"].notna().sum(),
        "tipo": "fix",
    })
    return df, log


def _step_fix_personas(df, log):
    col = "Personas en Vehiculo"
    if col not in df.columns:
        return df, log

    def _extract(val):
        s = str(val)
        if ";" in s:
            parts = s.split(";")
            try:
                return float(parts[-1].strip())
            except ValueError:
                return np.nan
        try:
            return float(s)
        except ValueError:
            return np.nan

    df[col] = df[col].apply(_extract)
    log.append({
        "paso": "Personas en Vehículo normalizado",
        "descripcion": "Valores 'X;Y' en 'Personas en Vehiculo' → extraído segundo valor",
        "afectados": df[col].notna().sum(),
        "tipo": "fix",
    })
    return df, log


def _step_fix_negatives(df, log):
    # Latitud/Longitud excluidas: las longitudes de EE.UU. son negativas por definición
    _SKIP = {"Latitud", "Longitud"}
    numeric_cols = [c for c in df.select_dtypes(include=[np.number]).columns if c not in _SKIP]
    neg_cols = []
    for col in numeric_cols:
        mask = df[col] < 0
        if mask.any():
            df.loc[mask, col] = np.nan
            neg_cols.append(f"{col}({mask.sum()})")
    log.append({
        "paso": "Valores negativos",
        "descripcion": f"Convertidos a NaN en: {neg_cols}" if neg_cols else "Sin valores negativos detectados",
        "afectados": len(neg_cols),
        "tipo": "warning" if neg_cols else "ok",
    })
    return df, log
