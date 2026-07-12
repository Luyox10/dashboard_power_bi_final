"""
components/sidebar.py
Sidebar ejecutivo azul oscuro con navegación jerárquica.
"""

from dash import html
import dash_bootstrap_components as dbc

NAV_ITEMS = [
    {"href": "/",        "label": "Resumen",            "icon": "📊"},
    {"href": "/estados", "label": "Estados",            "icon": "🗺️"},
    {"href": "/clima",   "label": "Clima",              "icon": "🌦️"},
    {"href": "/causas",  "label": "Causas",             "icon": "⚠️"},
    {"href": "/mapa",    "label": "Mapa",               "icon": "📍"},
    {"href": "/datos",   "label": "Dataset",            "icon": "🗃️"},
    {"href": "/acerca",  "label": "Acerca del proyecto","icon": "ℹ️"},
]


def build_sidebar() -> html.Div:
    nav_links = [
        dbc.NavLink(
            [
                html.Span(item["icon"], className="nav-icon"),
                html.Span(item["label"]),
            ],
            href=item["href"],
            active="exact",
            class_name="sidebar-nav-link",
        )
        for item in NAV_ITEMS
    ]

    return html.Div(
        id="sidebar",
        children=[
            # ── Brand ──
            html.Div(className="sidebar-brand", children=[
                html.Div(className="sidebar-logo-row", children=[
                    html.Div("🚗", className="sidebar-logo-icon"),
                    html.Div([
                        html.Div("AccidentesDash", className="sidebar-brand-name"),
                    ]),
                ]),
                html.Div("EE.UU. · NHTSA FARS · 2022", className="sidebar-brand-sub"),
            ]),

            # ── Nav label ──
            html.Div("Navegación", className="sidebar-section-label"),

            # ── Nav links ──
            dbc.Nav(nav_links, vertical=True, pills=False),

            # ── Spacer ──
            html.Div(style={"flex": "1", "minHeight": "20px"}),

            # ── Footer ──
            html.Div(className="sidebar-footer", children=[
                html.Div(className="sidebar-stats-pill", children=[
                    html.Span(className="sidebar-stats-dot"),
                    html.Span("39,221 registros cargados"),
                ]),
                html.Div("Dashboard v2.0 · © 2024", className="sidebar-footer-text"),
            ]),
        ],
    )
