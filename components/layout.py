"""
components/layout.py
Shell principal de la aplicación: sidebar + topbar + contenedor de página.
"""

from dash import html, dcc
from components.sidebar import build_sidebar
from components.navbar import build_navbar


def build_app_layout() -> html.Div:
    return html.Div(
        id="app-wrapper",
        children=[
            dcc.Location(id="url", refresh=False),
            build_sidebar(),
            html.Div(
                id="main-content",
                children=[
                    build_navbar(),
                    html.Div(id="page-content", className=""),
                ],
            ),
        ],
    )
