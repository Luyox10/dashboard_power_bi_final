"""
tests/test_data.py
Pruebas básicas de carga de datos y funciones de agregación.
Ejecutar con: python -m pytest tests/ -v
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import pandas as pd
import numpy as np


def test_csv_exists():
    """Verifica que el CSV existe en la ruta esperada."""
    from services.data_loader import get_csv_path
    assert os.path.isfile(get_csv_path()), "El archivo CSV no existe"


def test_data_loads():
    """Verifica que el DataFrame carga sin errores."""
    from services.data_loader import load_data
    df = load_data()
    assert isinstance(df, pd.DataFrame)
    assert len(df) > 0, "DataFrame está vacío"


def test_data_shape():
    """Verifica que el dataset tiene un número razonable de filas y columnas."""
    from services.data_loader import load_data
    df = load_data()
    assert len(df) > 1000, f"Se esperaban más de 1000 filas, se obtuvieron {len(df)}"
    assert len(df.columns) >= 10, "Se esperaban al menos 10 columnas"


def test_required_columns():
    """Verifica que existen las columnas clave."""
    from services.data_loader import load_data
    df = load_data()
    required = [
        "Estado", "Nombre de Estado", "Decesos", "Clima", "Luz",
        "Causa del Accidente", "Tipo de Accidente",
        "Nombre Mes", "Hora", "Latitud", "Longitud",
    ]
    for col in required:
        assert col in df.columns, f"Columna faltante: '{col}'"


def test_lat_lon_range():
    """Verifica que las coordenadas están dentro del rango de EE.UU."""
    from services.data_loader import load_data
    df = load_data().dropna(subset=["Latitud", "Longitud"])
    assert df["Latitud"].between(24, 50).all(), "Latitudes fuera de rango"
    assert df["Longitud"].between(-130, -60).all(), "Longitudes fuera de rango"


def test_decesos_non_negative():
    """Verifica que los decesos no son negativos."""
    from services.data_loader import load_data
    df = load_data()
    assert (df["Decesos"] >= 0).all(), "Se encontraron valores negativos en 'Decesos'"


def test_kpi_summary():
    """Verifica que el resumen KPI retorna los campos esperados."""
    from services.data_loader import load_data
    from utils.aggregations import kpi_summary
    df = load_data()
    kpis = kpi_summary(df)
    assert "total_accidentes" in kpis
    assert "total_decesos" in kpis
    assert "estados_afectados" in kpis
    assert kpis["total_accidentes"] > 0
    assert kpis["total_decesos"] > 0
    assert kpis["estados_afectados"] > 0


def test_accidents_by_state():
    """Verifica la agregación por estado."""
    from services.data_loader import load_data
    from utils.aggregations import accidents_by_state
    df = load_data()
    result = accidents_by_state(df)
    assert isinstance(result, pd.DataFrame)
    assert "Accidentes" in result.columns
    assert len(result) > 0


def test_accidents_by_month():
    """Verifica la agregación mensual."""
    from services.data_loader import load_data
    from utils.aggregations import accidents_by_month
    df = load_data()
    result = accidents_by_month(df)
    assert isinstance(result, pd.DataFrame)
    assert len(result) <= 12


def test_fmt_number():
    """Verifica el formateador de números."""
    from utils.formatting import fmt_number
    assert fmt_number(1000) == "1,000"
    assert fmt_number(39221) == "39,221"
    assert fmt_number(0) == "0"


def test_state_abbrev():
    """Verifica el diccionario de abreviaturas de estados."""
    from utils.formatting import get_state_abbrev
    assert get_state_abbrev("California") == "CA"
    assert get_state_abbrev("Texas") == "TX"
    assert get_state_abbrev("Florida") == "FL"


# ── Fase 2: Nuevas pruebas ────────────────────────────────────────────────────

def test_find_csv():
    """Verifica que find_csv() localiza el archivo sin hardcodear el nombre."""
    from services.data_loader import find_csv
    path = find_csv()
    assert os.path.isfile(path), f"CSV no encontrado: {path}"
    assert path.endswith(".csv")


def test_load_original_is_separate():
    """df_original no debe ser el mismo objeto que df_clean."""
    from services.data_loader import load_original, load_data
    df_orig = load_original()
    df_clean = load_data()
    assert df_orig is not df_clean, "df_original y df_clean son el mismo objeto"


def test_load_original_unmodified():
    """df_original debe tener más o igual filas que df_clean (limpieza nunca agrega filas)."""
    from services.data_loader import load_original, load_data
    df_orig = load_original()
    df_clean = load_data()
    assert len(df_orig) >= len(df_clean), "df_original tiene menos filas que df_clean"


def test_get_load_meta():
    """Verifica que get_load_meta() devuelve los campos de encoding y delimitador."""
    from services.data_loader import get_load_meta
    meta = get_load_meta()
    assert "encoding" in meta, "Falta 'encoding' en metadata"
    assert "delimiter" in meta, "Falta 'delimiter' en metadata"
    assert "raw_rows" in meta, "Falta 'raw_rows' en metadata"
    assert "raw_cols" in meta, "Falta 'raw_cols' en metadata"
    assert meta["raw_rows"] > 0
    assert meta["delimiter"] in [",", ";", "\t", "|"]


def test_cleaning_log_not_empty():
    """El log de limpieza debe tener entradas después de cargar datos."""
    from services.data_loader import load_data
    from utils.data_cleaning import get_cleaning_log
    load_data()
    log = get_cleaning_log()
    assert len(log) > 0, "El log de limpieza está vacío"
    for entry in log:
        assert "paso" in entry
        assert "descripcion" in entry
        assert "afectados" in entry
        assert "tipo" in entry


def test_quality_report_structure():
    """Verifica la estructura completa del reporte de calidad."""
    from services.data_quality import full_quality_report
    report = full_quality_report()
    required_keys = [
        "meta", "shape", "nulls_orig", "nulls_clean", "duplicates",
        "dtypes", "coordinates", "hours", "months", "negatives",
        "empty_cols", "col_names", "cleaning_log",
    ]
    for key in required_keys:
        assert key in report, f"Falta clave '{key}' en el reporte de calidad"


def test_quality_shape():
    """shape debe contener las dimensiones correctas."""
    from services.data_quality import full_quality_report
    report = full_quality_report()
    shape = report["shape"]
    assert "original" in shape
    assert "limpio" in shape
    assert shape["diff_filas"] >= 0


def test_quality_coordinates():
    """El reporte de coordenadas debe ser un dict con las claves esperadas."""
    from services.data_quality import full_quality_report
    coords = full_quality_report()["coordinates"]
    assert "lat_invalidas" in coords
    assert "lon_invalidas" in coords
    assert "sin_coordenadas" in coords
    assert coords["lat_invalidas"] >= 0
    assert coords["lon_invalidas"] >= 0


def test_quality_hours():
    """El reporte de horas debe reportar inválidas y nulas."""
    from services.data_quality import full_quality_report
    hours = full_quality_report()["hours"]
    assert "invalidas" in hours
    assert "nulas" in hours


def test_quality_no_negative_decesos():
    """Después de limpieza no deben existir decesos negativos."""
    from services.data_loader import load_data
    df = load_data()
    assert (df["Decesos"] >= 0).all(), "Hay decesos negativos en df_clean"


def test_renamed_column_rural_urbano():
    """Columna 'Rural o Urbanoo' debe renombrarse a 'Rural o Urbano'."""
    from services.data_loader import load_data
    df = load_data()
    assert "Rural o Urbanoo" not in df.columns, "'Rural o Urbanoo' aún está presente en df_clean"
    assert "Rural o Urbano" in df.columns, "Falta 'Rural o Urbano' en df_clean"


def test_mes_num_column_created():
    """La columna 'Mes Num' debe existir en df_clean."""
    from services.data_loader import load_data
    df = load_data()
    assert "Mes Num" in df.columns, "Falta columna 'Mes Num' en df_clean"
    valid = df["Mes Num"].dropna()
    assert valid.between(1, 12).all(), "Hay valores en 'Mes Num' fuera de [1–12]"


def test_nombre_dia_texto_created():
    """La columna 'Nombre Dia Texto' debe existir en df_clean."""
    from services.data_loader import load_data
    df = load_data()
    assert "Nombre Dia Texto" in df.columns, "Falta columna 'Nombre Dia Texto'"
