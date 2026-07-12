"""
services/data_loader.py
Auto-descubrimiento del CSV dentro de dataset/, detección de encoding y
delimitador, y caché separada para df_original y df_clean.
"""

import os
import glob
import pandas as pd
import numpy as np

_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DATASET_DIR = os.path.join(_BASE_DIR, "dataset")

# Caches en módulo
_df_original_cache: pd.DataFrame | None = None
_df_clean_cache: pd.DataFrame | None = None
_csv_path_cache: str | None = None
_load_meta_cache: dict | None = None


# ── Descubrimiento ────────────────────────────────────────────────────────────

def find_csv() -> str:
    """
    Busca automáticamente el único CSV dentro de dataset/.
    Lanza FileNotFoundError si no encuentra ninguno.
    """
    global _csv_path_cache
    if _csv_path_cache:
        return _csv_path_cache
    matches = glob.glob(os.path.join(_DATASET_DIR, "*.csv"))
    if not matches:
        raise FileNotFoundError(
            f"No se encontró ningún archivo CSV en: {_DATASET_DIR}"
        )
    _csv_path_cache = matches[0]
    return _csv_path_cache


def get_csv_path() -> str:
    return find_csv()


# ── Detección de encoding y delimitador ──────────────────────────────────────

_ENCODINGS = ["utf-8-sig", "utf-8", "latin-1", "cp1252"]
_DELIMITERS = [",", ";", "\t", "|"]


def _detect_encoding_delimiter(path: str) -> tuple[str, str]:
    """
    Prueba combinaciones de encoding × delimitador y devuelve la primera
    que lee el archivo con más de 1 columna en la primera fila.
    """
    with open(path, "rb") as fh:
        raw = fh.read(8192)

    # Intentar con chardet si está disponible
    detected_enc = None
    try:
        import chardet
        result = chardet.detect(raw)
        if result.get("confidence", 0) > 0.7:
            detected_enc = result["encoding"]
    except ImportError:
        pass

    candidates = list(_ENCODINGS)
    if detected_enc and detected_enc not in candidates:
        candidates.insert(0, detected_enc)

    for enc in candidates:
        for delim in _DELIMITERS:
            try:
                df_probe = pd.read_csv(
                    path, encoding=enc, sep=delim,
                    nrows=3, low_memory=False
                )
                if len(df_probe.columns) > 1:
                    return enc, delim
            except Exception:
                continue

    # fallback
    return "utf-8", ","


# ── Lectura cruda ─────────────────────────────────────────────────────────────

def _read_raw() -> tuple[pd.DataFrame, dict]:
    """Lee el CSV crudo y devuelve (df_original, metadata)."""
    path = find_csv()
    enc, delim = _detect_encoding_delimiter(path)

    df = pd.read_csv(path, encoding=enc, sep=delim, low_memory=False)

    meta = {
        "csv_path": path,
        "csv_filename": os.path.basename(path),
        "encoding": enc,
        "delimiter": delim,
        "raw_rows": len(df),
        "raw_cols": len(df.columns),
    }
    return df, meta


# ── API pública ───────────────────────────────────────────────────────────────

def load_original() -> pd.DataFrame:
    """DataFrame crudo tal como sale del CSV (sólo renombrado mínimo)."""
    global _df_original_cache, _load_meta_cache
    if _df_original_cache is None:
        raw, meta = _read_raw()
        _load_meta_cache = meta
        _df_original_cache = raw
    return _df_original_cache


def load_data() -> pd.DataFrame:
    """DataFrame limpio y enriquecido (cacheado). Éste se usa en todos los callbacks."""
    global _df_clean_cache
    if _df_clean_cache is None:
        raw = load_original()
        from utils.data_cleaning import clean_dataframe
        _df_clean_cache = clean_dataframe(raw)
    return _df_clean_cache


def get_load_meta() -> dict:
    """Metadata de la última carga (encoding, delimitador, tamaño…)."""
    load_original()  # asegura que se haya cargado
    return _load_meta_cache or {}


def get_column_names() -> list[str]:
    return list(load_data().columns)


def invalidate_cache() -> None:
    """Descarta los caches para forzar una re-lectura (útil en tests)."""
    global _df_original_cache, _df_clean_cache, _csv_path_cache, _load_meta_cache
    _df_original_cache = None
    _df_clean_cache = None
    _csv_path_cache = None
    _load_meta_cache = None
