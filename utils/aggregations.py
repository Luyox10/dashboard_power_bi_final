"""
utils/aggregations.py
Funciones de agregación reutilizables para los callbacks de cada página.
"""

import pandas as pd
import numpy as np
from utils.data_cleaning import MONTH_ORDER


def accidents_by_state(df: pd.DataFrame) -> pd.DataFrame:
    """Total de accidentes y decesos por estado."""
    return (
        df.groupby(["Estado", "Nombre de Estado"], as_index=False)
        .agg(Accidentes=("Numero de Caso", "count"), Decesos=("Decesos", "sum"))
        .sort_values("Accidentes", ascending=False)
    )


def accidents_by_month(df: pd.DataFrame) -> pd.DataFrame:
    """Total de accidentes por mes (ordenado cronológicamente)."""
    grp = (
        df.groupby("Nombre Mes", as_index=False)
        .agg(Accidentes=("Numero de Caso", "count"), Decesos=("Decesos", "sum"))
    )
    grp["Orden"] = grp["Nombre Mes"].map(
        {m: i for i, m in enumerate(MONTH_ORDER)}
    )
    return grp.sort_values("Orden").drop(columns="Orden")


def accidents_by_hour(df: pd.DataFrame) -> pd.DataFrame:
    """Distribución de accidentes por hora del día."""
    return (
        df.dropna(subset=["Hora"])
        .groupby("Hora", as_index=False)
        .agg(Accidentes=("Numero de Caso", "count"))
        .sort_values("Hora")
    )


def accidents_by_day_of_week(df: pd.DataFrame) -> pd.DataFrame:
    """Distribución por día de la semana."""
    day_order = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
    grp = (
        df.dropna(subset=["Nombre Dia Texto"])
        .groupby("Nombre Dia Texto", as_index=False)
        .agg(Accidentes=("Numero de Caso", "count"))
    )
    grp["Orden"] = grp["Nombre Dia Texto"].map({d: i for i, d in enumerate(day_order)})
    return grp.sort_values("Orden").drop(columns="Orden")


def accidents_by_climate(df: pd.DataFrame) -> pd.DataFrame:
    """Distribución por condición climática."""
    return (
        df.groupby("Clima", as_index=False)
        .agg(Accidentes=("Numero de Caso", "count"), Decesos=("Decesos", "sum"))
        .sort_values("Accidentes", ascending=False)
    )


def accidents_by_light(df: pd.DataFrame) -> pd.DataFrame:
    """Distribución por condición de luz."""
    return (
        df.groupby("Luz", as_index=False)
        .agg(Accidentes=("Numero de Caso", "count"), Decesos=("Decesos", "sum"))
        .sort_values("Accidentes", ascending=False)
    )


def accidents_by_cause(df: pd.DataFrame) -> pd.DataFrame:
    """Top causas de accidente."""
    return (
        df.groupby("Causa del Accidente", as_index=False)
        .agg(Accidentes=("Numero de Caso", "count"), Decesos=("Decesos", "sum"))
        .sort_values("Accidentes", ascending=False)
    )


def accidents_by_type(df: pd.DataFrame) -> pd.DataFrame:
    """Distribución por tipo de accidente."""
    return (
        df.groupby("Tipo de Accidente", as_index=False)
        .agg(Accidentes=("Numero de Caso", "count"), Decesos=("Decesos", "sum"))
        .sort_values("Accidentes", ascending=False)
    )


def accidents_by_urban_rural(df: pd.DataFrame) -> pd.DataFrame:
    """Distribución rural vs urbano."""
    col = "Rural o Urbano" if "Rural o Urbano" in df.columns else "Rural o Urbanoo"
    if col not in df.columns:
        return pd.DataFrame(columns=[col, "Accidentes", "Decesos"])
    return (
        df.groupby(col, as_index=False)
        .agg(Accidentes=("Numero de Caso", "count"), Decesos=("Decesos", "sum"))
        .sort_values("Accidentes", ascending=False)
    )


def accidents_by_work_zone(df: pd.DataFrame) -> pd.DataFrame:
    """Distribución por zona de trabajo (sí/no/tipo)."""
    col = "Zona de Trabajo" if "Zona de Trabajo" in df.columns else None
    if col is None:
        return pd.DataFrame(columns=["Zona de Trabajo", "Accidentes", "Decesos"])
    return (
        df.dropna(subset=[col])
        .groupby(col, as_index=False)
        .agg(Accidentes=("Numero de Caso", "count"), Decesos=("Decesos", "sum"))
        .sort_values("Accidentes", ascending=False)
    )


def kpi_summary(df: pd.DataFrame) -> dict:
    """Diccionario con KPIs principales."""
    return {
        "total_accidentes": len(df),
        "total_decesos": int(df["Decesos"].sum()),
        "promedio_decesos_por_accidente": round(df["Decesos"].mean(), 3),
        "estados_afectados": df["Nombre de Estado"].nunique(),
        "mes_mas_accidentes": df.groupby("Nombre Mes")["Numero de Caso"].count().idxmax()
        if "Nombre Mes" in df.columns else "N/D",
        "hora_pico": int(df["Hora"].mode()[0]) if "Hora" in df.columns and len(df) > 0 else 0,
        "total_peatones": int(df["Peatones"].sum()) if "Peatones" in df.columns else 0,
        "total_vehiculos": int(df["Vehiculos automotores"].sum())
        if "Vehiculos automotores" in df.columns else 0,
    }
