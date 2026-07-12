"""
components/cards.py
Tarjetas KPI y chart cards para el tema ejecutivo claro.
"""

from dash import html
import dash_bootstrap_components as dbc

# Mapa: accent → color del icon-box
_ICON_BOX_CLASS = {
    "accent-red":    "red",
    "accent-blue":   "blue",
    "accent-green":  "green",
    "accent-orange": "orange",
    "accent-purple": "purple",
}


def kpi_card(
    value: str,
    label: str,
    icon: str = "📌",
    accent: str = "accent-red",
    delta: str | None = None,
    delta_positive: bool = True,
) -> html.Div:
    """
    Tarjeta KPI ejecutiva con borde superior de color, icon box y valor grande.
    accent: 'accent-red' | 'accent-blue' | 'accent-green' | 'accent-orange' | 'accent-purple'
    """
    icon_cls = _ICON_BOX_CLASS.get(accent, "blue")

    delta_el = []
    if delta:
        cls = "kpi-delta positive" if delta_positive else "kpi-delta negative"
        arrow = "▲" if delta_positive else "▼"
        delta_el = [html.Div([arrow, f" {delta}"], className=cls)]

    return html.Div(
        className=f"kpi-card {accent}",
        children=[
            html.Div(className="kpi-header", children=[
                html.Div(icon, className=f"kpi-icon-box {icon_cls}"),
            ]),
            html.Div(value, className="kpi-value"),
            html.Div(label, className="kpi-label"),
            *delta_el,
        ],
    )


def chart_card(
    title: str,
    children,
    subtitle: str = "",
    extra_header=None,
) -> html.Div:
    """Tarjeta contenedora para gráficos con encabezado y subtítulo opcionales."""
    header_right = [html.Div(extra_header)] if extra_header else []
    return html.Div(
        className="chart-card",
        children=[
            html.Div(className="chart-card-header", children=[
                html.Div([
                    html.Div(title, className="chart-title"),
                    html.Div(subtitle, className="chart-subtitle") if subtitle else None,
                ]),
                *header_right,
            ]),
            children,
        ],
    )
