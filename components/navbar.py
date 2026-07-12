"""
components/navbar.py
Topbar ejecutivo: breadcrumb, título dinámico, badges de estado.
"""

from dash import html

PAGE_TITLES = {
    "/":         "Resumen General",
    "/estados":  "Análisis por Estado",
    "/clima":    "Clima y Condiciones Ambientales",
    "/causas":   "Causas y Tipos de Accidente",
    "/mapa":     "Mapa Geoespacial de Accidentes",
    "/datos":    "Dataset y Calidad de Datos",
    "/acerca":   "Acerca del Proyecto",
}


def build_navbar() -> html.Div:
    return html.Div(
        id="topbar",
        children=[
            html.Div(className="topbar-left", children=[
                html.Span("AccidentesDash", className="topbar-breadcrumb"),
                html.Span("/", className="topbar-sep"),
                html.H6(id="topbar-title", children="Resumen General", style={
                    "fontSize": "15px", "fontWeight": "600",
                    "color": "#1a202c", "margin": "0",
                }),
            ]),
            html.Div(className="topbar-right", children=[
                html.Span(
                    children=[
                        html.Span(className="badge-live-dot"),
                        html.Span(" Datos activos"),
                    ],
                    className="badge-live",
                ),
                html.Span("39,221 registros · USA 2022", className="badge-count"),
            ]),
        ],
    )
