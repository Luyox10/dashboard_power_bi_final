"""
app.py
Punto de entrada principal del Dashboard de Accidentes USA 2022.
Ejecutar con: python app.py
"""

import dash
import dash_bootstrap_components as dbc
from dash import Input, Output, callback

from components.layout import build_app_layout
from components.navbar import PAGE_TITLES

app = dash.Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.BOOTSTRAP,
        "https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap",
    ],
    suppress_callback_exceptions=True,
    title="Dashboard Accidentes USA 2022",
    meta_tags=[
        {"name": "viewport", "content": "width=device-width, initial-scale=1"},
        {"name": "description", "content": "Análisis interactivo de accidentes de tránsito en EE.UU. 2022"},
    ],
)

server = app.server
app.layout = build_app_layout()


@callback(
    Output("page-content", "children"),
    Output("topbar-title", "children"),
    Input("url", "pathname"),
)
def render_page(pathname: str):
    """Enruta la URL al módulo de página correspondiente."""
    import pages.dashboard as pg_dashboard
    import pages.estados as pg_estados
    import pages.clima as pg_clima
    import pages.causas as pg_causas
    import pages.mapa as pg_mapa
    import pages.dataset as pg_dataset
    import pages.acerca as pg_acerca

    route_map = {
        "/":         (pg_dashboard.layout, PAGE_TITLES.get("/", "Dashboard")),
        "/estados":  (pg_estados.layout,   PAGE_TITLES.get("/estados", "Estados")),
        "/clima":    (pg_clima.layout,     PAGE_TITLES.get("/clima", "Clima")),
        "/causas":   (pg_causas.layout,    PAGE_TITLES.get("/causas", "Causas")),
        "/mapa":     (pg_mapa.layout,      PAGE_TITLES.get("/mapa", "Mapa")),
        "/datos":    (pg_dataset.layout,   PAGE_TITLES.get("/datos", "Dataset")),
        "/acerca":   (pg_acerca.layout,    PAGE_TITLES.get("/acerca", "Acerca")),
    }

    if pathname in route_map:
        layout_fn, title = route_map[pathname]
        return layout_fn(), title

    # 404
    from dash import html
    return (
        html.Div(
            style={"textAlign": "center", "paddingTop": "80px"},
            children=[
                html.H1("404", style={"fontSize": "72px", "color": "#e53e3e", "fontWeight": "800"}),
                html.P(f"Página no encontrada: {pathname}", style={"color": "#718096"}),
                html.A("← Volver al Dashboard", href="/", style={"color": "#3182ce"}),
            ],
        ),
        "404 — No encontrado",
    )


if __name__ == "__main__":
    print("=" * 60)
    print("  Dashboard Accidentes USA 2022")
    print("  Iniciando servidor en http://127.0.0.1:8050")
    print("=" * 60)
    app.run(debug=True, host="127.0.0.1", port=8050)
