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

# Registrar la app como instancia activa de Dash antes de importar páginas
# para que los @callback de cada módulo se asocien a esta app (Dash 4.x)
dash.register_page = lambda *a, **kw: None  # no-op guard

# Importar páginas para que sus @callback queden en GLOBAL_CALLBACK_MAP
import pages.dashboard  # noqa: E402
import pages.estados   # noqa: E402
import pages.clima     # noqa: E402
import pages.causas    # noqa: E402
import pages.mapa      # noqa: E402
import pages.dataset   # noqa: E402
import pages.acerca    # noqa: E402

# Dash 4.x: transferir GLOBAL_CALLBACK_MAP → app.callback_map manualmente
# (normalmente ocurre en _generate_scripts_html, pero lo forzamos aquí)
from dash import _callback as _cb_module
for _k in list(_cb_module.GLOBAL_CALLBACK_MAP):
    if _k not in app.callback_map:
        app.callback_map[_k] = _cb_module.GLOBAL_CALLBACK_MAP.pop(_k)
app._callback_list.extend(_cb_module.GLOBAL_CALLBACK_LIST)
_cb_module.GLOBAL_CALLBACK_LIST.clear()


@app.callback(
    Output("page-content", "children"),
    Output("topbar-title", "children"),
    Input("url", "pathname"),
)
def render_page(pathname: str):
    """Enruta la URL al módulo de página correspondiente."""
    pg_dashboard = pages.dashboard
    pg_estados   = pages.estados
    pg_clima     = pages.clima
    pg_causas    = pages.causas
    pg_mapa      = pages.mapa
    pg_dataset   = pages.dataset
    pg_acerca    = pages.acerca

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
    app.run(debug=True, host="127.0.0.1", port=8050, use_reloader=False)
