"""
utils/formatting.py
Helpers de formato para números, fechas y etiquetas en la UI.
"""

import locale


def fmt_number(n: int | float, decimals: int = 0) -> str:
    """Formatea un número con separadores de miles."""
    try:
        if decimals == 0:
            return f"{int(n):,}"
        return f"{float(n):,.{decimals}f}"
    except (TypeError, ValueError):
        return str(n)


def fmt_percent(value: float, total: float, decimals: int = 1) -> str:
    """Devuelve '12.3%' dado value y total."""
    if total == 0:
        return "0%"
    return f"{value / total * 100:.{decimals}f}%"


def short_label(text: str, max_len: int = 30) -> str:
    """Trunca etiquetas largas para gráficos."""
    if isinstance(text, str) and len(text) > max_len:
        return text[:max_len - 1] + "…"
    return str(text)


def hour_label(hour: int) -> str:
    """Convierte hora int a string '08:00'."""
    try:
        return f"{int(hour):02d}:00"
    except (TypeError, ValueError):
        return str(hour)


STATE_ABBREV = {
    "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR",
    "California": "CA", "Colorado": "CO", "Connecticut": "CT", "Delaware": "DE",
    "Florida": "FL", "Georgia": "GA", "Hawaii": "HI", "Idaho": "ID",
    "Illinois": "IL", "Indiana": "IN", "Iowa": "IA", "Kansas": "KS",
    "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME", "Maryland": "MD",
    "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN", "Mississippi": "MS",
    "Missouri": "MO", "Montana": "MT", "Nebraska": "NE", "Nevada": "NV",
    "New Hampshire": "NH", "New Jersey": "NJ", "New Mexico": "NM",
    "New York": "NY", "North Carolina": "NC", "North Dakota": "ND",
    "Ohio": "OH", "Oklahoma": "OK", "Oregon": "OR", "Pennsylvania": "PA",
    "Rhode Island": "RI", "South Carolina": "SC", "South Dakota": "SD",
    "Tennessee": "TN", "Texas": "TX", "Utah": "UT", "Vermont": "VT",
    "Virginia": "VA", "Washington": "WA", "West Virginia": "WV",
    "Wisconsin": "WI", "Wyoming": "WY", "District of Columbia": "DC",
}


def get_state_abbrev(state_name: str) -> str:
    """Devuelve la abreviatura de 2 letras para un estado."""
    return STATE_ABBREV.get(state_name, state_name[:2].upper())
