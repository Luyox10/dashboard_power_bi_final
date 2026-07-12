"""
pages/mapa.py
FASE 4 — Mapa geoespacial con OpenStreetMap (sin token).
Tooltips: Estado, Ciudad, Clima, Tipo de Accidente, Decesos.
Filtros: Estado · Mes · Clima · Tipo de accidente.
"""

from dash import html, dcc, Input, Output, callback
import dash_bootstrap_components as dbc
import plotly.express as px

from services.data_loader import load_data
from utils.data_cleaning import MONTH_ORDER
from components.cards import chart_card
from components.charts import empty_figure, PLOTLY_TEMPLATE


def layout() -> html.Div:
    df = load_data()
    estados_opts = [{"label": e, "value": e} for e in sorted(df["Nombre de Estado"].dropna().unique())]
    meses_opts   = [{"label": m, "value": m} for m in MONTH_ORDER if m in df["Nombre Mes"].values]
    climas_opts  = [{"label": c, "value": c} for c in sorted(df["Clima"].dropna().unique())]
    tipos_opts   = [{"label": t, "value": t} for t in sorted(df["Tipo de Accidente"].dropna().unique())]

    return html.Div([
        html.Div(className="page-header", children=[
            html.H1("Mapa Geoespacial de Accidentes", className="page-header-title"),
            html.P(
                "Distribución geográfica de accidentes registrados en 2022 · "
                "Color = fallecidos · OpenStreetMap",
                className="page-header-subtitle",
            ),
        ]),

        # ── Filtros ──
        html.Div(className="filter-strip", children=[
            html.Div(className="filter-strip-title", children=["🔍 ", "Filtros"]),
            dbc.Row([
                dbc.Col([
                    html.Div("Estado", className="filter-label"),
                    dcc.Dropdown(id="mapa-f-estado", options=estados_opts,
                                 placeholder="Todos", clearable=True, multi=True),
                ], xs=12, sm=6, lg=3),
                dbc.Col([
                    html.Div("Mes", className="filter-label"),
                    dcc.Dropdown(id="mapa-f-mes", options=meses_opts,
                                 placeholder="Todos", clearable=True, multi=True),
                ], xs=12, sm=6, lg=3),
                dbc.Col([
                    html.Div("Clima", className="filter-label"),
                    dcc.Dropdown(id="mapa-f-clima", options=climas_opts,
                                 placeholder="Todos", clearable=True, multi=True),
                ], xs=12, sm=6, lg=3),
                dbc.Col([
                    html.Div("Tipo de accidente", className="filter-label"),
                    dcc.Dropdown(id="mapa-f-tipo", options=tipos_opts,
                                 placeholder="Todos", clearable=True, multi=True),
                ], xs=12, sm=6, lg=3),
            ], className="g-2 mb-2"),
            dbc.Row([
                dbc.Col([
                    html.Div("Máximo de puntos a mostrar", className="filter-label"),
                    dcc.Slider(
                        id="mapa-slider-n",
                        min=500, max=15000, step=500,
                        value=5000,
                        marks={500: "500", 5000: "5k", 10000: "10k", 15000: "15k"},
                        tooltip={"placement": "bottom", "always_visible": False},
                    ),
                ], xs=12, md=6),
            ], className="g-2 mt-2"),
        ]),

        # ── Contador dinámico ──
        html.Div(id="mapa-count-label",
                 style={"fontSize": "12px", "color": "#718096", "marginBottom": "8px"}),

        # ── Mapa ──
        chart_card(
            "Mapa de Accidentes USA 2022",
            dcc.Loading(
                type="circle", color="#3182ce",
                children=dcc.Graph(
                    id="mapa-scatter",
                    config={"displayModeBar": True, "scrollZoom": True},
                    style={"height": "560px"},
                ),
            ),
            subtitle="Cada punto = un accidente · hover para ver detalles · zoom libre",
        ),
    ])


@callback(
    Output("mapa-scatter",      "figure"),
    Output("mapa-count-label",  "children"),
    Input("mapa-f-estado",  "value"),
    Input("mapa-f-mes",     "value"),
    Input("mapa-f-clima",   "value"),
    Input("mapa-f-tipo",    "value"),
    Input("mapa-slider-n",  "value"),
)
def update_mapa(estados, meses, climas, tipos, n_points):
    df = load_data()

    # ── aplicar filtros ──
    if estados:
        df = df[df["Nombre de Estado"].isin(estados if isinstance(estados, list) else [estados])]
    if meses:
        df = df[df["Nombre Mes"].isin(meses if isinstance(meses, list) else [meses])]
    if climas:
        df = df[df["Clima"].isin(climas if isinstance(climas, list) else [climas])]
    if tipos:
        df = df[df["Tipo de Accidente"].isin(tipos if isinstance(tipos, list) else [tipos])]

    df_geo = df.dropna(subset=["Latitud", "Longitud"]).copy()
    total_geo = len(df_geo)

    if df_geo.empty:
        return (
            empty_figure("⚠️ Sin datos geográficos para los filtros seleccionados"),
            "0 puntos en el mapa",
        )

    n_points = n_points or 5000
    if len(df_geo) > n_points:
        df_geo = df_geo.sample(n=n_points, random_state=42)

    # ── columnas para hover ──
    _hover = {
        col: True
        for col in ["Nombre de Estado", "Nombre Ciudad",
                    "Clima", "Tipo de Accidente", "Decesos"]
        if col in df_geo.columns
    }
    _hover.update({"Latitud": False, "Longitud": False})

    dec_col = "Decesos" if "Decesos" in df_geo.columns else None

    fig = px.scatter_mapbox(
        df_geo,
        lat="Latitud",
        lon="Longitud",
        color=dec_col,
        color_continuous_scale="OrRd",
        range_color=(0, max(1, int(df_geo[dec_col].quantile(0.95))))
            if dec_col else None,
        size_max=7,
        zoom=3.5,
        center={"lat": 39.5, "lon": -98.35},
        mapbox_style="open-street-map",
        hover_data=_hover,
        template=PLOTLY_TEMPLATE,
        opacity=0.75,
    )

    # ── tooltip personalizado ──
    hover_cols = [c for c in ["Nombre de Estado", "Nombre Ciudad",
                               "Clima", "Tipo de Accidente", "Decesos"]
                  if c in df_geo.columns]
    if len(hover_cols) >= 5:
        fig.update_traces(
            marker=dict(size=5),
            hovertemplate=(
                "<b>%{customdata[0]}</b> · %{customdata[1]}<br>"
                "Clima: %{customdata[2]}<br>"
                "Tipo: %{customdata[3]}<br>"
                "Fallecidos: <b>%{customdata[4]}</b>"
                "<extra></extra>"
            ),
        )
    else:
        fig.update_traces(marker=dict(size=5))

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=0, t=0, b=0),
        height=560,
        coloraxis_colorbar=dict(
            title="Fallecidos",
            tickfont=dict(size=10, color="#4a5568"),
            titlefont=dict(size=11, color="#4a5568"),
            thickness=12, len=0.55,
        ),
        font=dict(family="Inter, sans-serif", size=11, color="#1a202c"),
    )

    label = (
        f"Mostrando {len(df_geo):,} puntos de {total_geo:,} "
        f"accidentes con coordenadas válidas"
    )
    return fig, label
