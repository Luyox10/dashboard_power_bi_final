"""
components/filters.py
Paneles de filtros reutilizables para las distintas páginas.
"""

from dash import html, dcc
import dash_bootstrap_components as dbc
from services.data_loader import load_data
from utils.data_cleaning import MONTH_ORDER


def _df():
    return load_data()


def month_dropdown(component_id: str = "filter-mes", multi: bool = True) -> dcc.Dropdown:
    meses = [m for m in MONTH_ORDER if m in _df()["Nombre Mes"].unique()]
    return dcc.Dropdown(
        id=component_id,
        options=[{"label": m, "value": m} for m in meses],
        value=None,
        multi=multi,
        placeholder="Todos los meses",
        clearable=True,
        style={"fontSize": "13px"},
    )


def state_dropdown(component_id: str = "filter-estado", multi: bool = True) -> dcc.Dropdown:
    estados = sorted(_df()["Nombre de Estado"].dropna().unique())
    return dcc.Dropdown(
        id=component_id,
        options=[{"label": e, "value": e} for e in estados],
        value=None,
        multi=multi,
        placeholder="Todos los estados",
        clearable=True,
        style={"fontSize": "13px"},
    )


def climate_dropdown(component_id: str = "filter-clima", multi: bool = True) -> dcc.Dropdown:
    climas = sorted(_df()["Clima"].dropna().unique())
    return dcc.Dropdown(
        id=component_id,
        options=[{"label": c, "value": c} for c in climas],
        value=None,
        multi=multi,
        placeholder="Todas las condiciones",
        clearable=True,
        style={"fontSize": "13px"},
    )


def cause_dropdown(component_id: str = "filter-causa", multi: bool = True) -> dcc.Dropdown:
    causas = sorted(_df()["Causa del Accidente"].dropna().unique())
    return dcc.Dropdown(
        id=component_id,
        options=[{"label": c, "value": c} for c in causas],
        value=None,
        multi=multi,
        placeholder="Todas las causas",
        clearable=True,
        style={"fontSize": "13px"},
    )


def filter_panel(title: str, children: list) -> html.Div:
    """Contenedor estilizado para controles de filtro."""
    return html.Div(
        className="filter-panel",
        children=[
            html.Div(f"🔍 {title}", className="filter-title"),
            dbc.Row(children, className="g-2 align-items-end"),
        ],
    )
