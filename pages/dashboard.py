"""
pages/dashboard.py
FASE 4 — Resumen con métricas reales del CSV.

KPIs   : total accidentes, fallecidos, estados afectados, ciudades registradas.
Gráficos:
  Fila 2: top-10 estados (barh) | accidentes por mes (línea) | por hora (columnas)
  Fila 3: por clima (donut)     | principales causas (barh)   | tipo de accidente (barh)
Fila 4 : mapa scatter OpenStreetMap (sin token).
Filtros: Estado · Mes · Clima · Tipo de accidente → actualizan todo.
"""

from dash import html, dcc, Input, Output, callback
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import plotly.express as px

from services.data_loader import load_data
from utils.aggregations import (
    accidents_by_month, accidents_by_hour,
    accidents_by_state, accidents_by_climate,
    accidents_by_cause, accidents_by_type,
)
from utils.formatting import fmt_number
from utils.data_cleaning import MONTH_ORDER
from components.cards import kpi_card, chart_card
from components.charts import apply_layout, empty_figure, PLOTLY_TEMPLATE, PALETTE

# ── paleta auxiliar ────────────────────────────────────────────────────────────
_DONUT_COLORS = [
    "#3182ce", "#38a169", "#dd6b20", "#805ad5",
    "#2b6cb0", "#d69e2e", "#319795", "#e53e3e",
    "#718096", "#b7791f",
]


# ── helpers ───────────────────────────────────────────────────────────────────

def _filter_df(df, estados, meses, climas, tipos):
    """Aplica los 4 filtros globales al DataFrame."""
    if estados:
        vals = estados if isinstance(estados, list) else [estados]
        df = df[df["Nombre de Estado"].isin(vals)]
    if meses:
        vals = meses if isinstance(meses, list) else [meses]
        df = df[df["Nombre Mes"].isin(vals)]
    if climas:
        vals = climas if isinstance(climas, list) else [climas]
        df = df[df["Clima"].isin(vals)]
    if tipos:
        vals = tipos if isinstance(tipos, list) else [tipos]
        df = df[df["Tipo de Accidente"].isin(vals)]
    return df


def _graph(graph_id, height=300):
    """dcc.Graph envuelto en dcc.Loading."""
    return dcc.Loading(
        type="circle",
        color="#3182ce",
        children=dcc.Graph(
            id=graph_id,
            config={"displayModeBar": False, "responsive": True},
            style={"height": f"{height}px"},
        ),
    )


def layout() -> html.Div:
    df = load_data()
    estados_opts = [{"label": e, "value": e} for e in sorted(df["Nombre de Estado"].dropna().unique())]
    meses_opts   = [{"label": m, "value": m} for m in MONTH_ORDER if m in df["Nombre Mes"].values]
    climas_opts  = [{"label": c, "value": c} for c in sorted(df["Clima"].dropna().unique())]
    tipos_opts   = [{"label": t, "value": t} for t in sorted(df["Tipo de Accidente"].dropna().unique())]

    return html.Div([

        # ── Encabezado ──
        html.Div(className="page-header", children=[
            html.H1(
                "Dashboard de Accidentes de Tránsito — EE.UU. 2022",
                className="page-header-title",
            ),
            html.P(
                "Análisis interactivo de accidentes registrados durante el año 2022 · Fuente: NHTSA FARS",
                className="page-header-subtitle",
            ),
        ]),

        # ── Filtros globales ──
        html.Div(className="filter-strip", children=[
            html.Div(className="filter-strip-title", children=["🔍 ", "Filtros globales"]),
            dbc.Row([
                dbc.Col([
                    html.Div("Estado", className="filter-label"),
                    dcc.Dropdown(id="dash-f-estado", options=estados_opts,
                                 placeholder="Todos los estados", clearable=True, multi=True),
                ], xs=12, sm=6, lg=3),
                dbc.Col([
                    html.Div("Mes", className="filter-label"),
                    dcc.Dropdown(id="dash-f-mes", options=meses_opts,
                                 placeholder="Todos los meses", clearable=True, multi=True),
                ], xs=12, sm=6, lg=3),
                dbc.Col([
                    html.Div("Clima", className="filter-label"),
                    dcc.Dropdown(id="dash-f-clima", options=climas_opts,
                                 placeholder="Todas las condiciones", clearable=True, multi=True),
                ], xs=12, sm=6, lg=3),
                dbc.Col([
                    html.Div("Tipo de accidente", className="filter-label"),
                    dcc.Dropdown(id="dash-f-tipo", options=tipos_opts,
                                 placeholder="Todos los tipos", clearable=True, multi=True),
                ], xs=12, sm=6, lg=3),
            ], className="g-2"),
        ]),

        # ── Fila 1: KPIs ──
        dbc.Row(id="dash-kpi-row", className="g-3 mb-3"),

        # ── Fila 2: Estado | Mes | Hora ──
        dbc.Row([
            dbc.Col(chart_card(
                "Top 10 Estados",
                _graph("dash-chart-estado", 300),
                subtitle="Accidentes por estado · barras horizontales",
            ), xs=12, lg=4),
            dbc.Col(chart_card(
                "Accidentes por Mes",
                _graph("dash-chart-mes", 300),
                subtitle="Tendencia mensual · línea con marcadores",
            ), xs=12, lg=5),
            dbc.Col(chart_card(
                "Accidentes por Hora",
                _graph("dash-chart-hora", 300),
                subtitle="Distribución 0–23 h · hora pico destacada",
            ), xs=12, lg=3),
        ], className="g-3 mb-3"),

        # ── Fila 3: Clima | Causas | Tipo ──
        dbc.Row([
            dbc.Col(chart_card(
                "Accidentes por Clima",
                _graph("dash-chart-clima", 310),
                subtitle="Distribución porcentual · donut",
            ), xs=12, lg=4),
            dbc.Col(chart_card(
                "Top 10 Causas",
                _graph("dash-chart-causas", 310),
                subtitle="Causa del primer evento del accidente",
            ), xs=12, lg=4),
            dbc.Col(chart_card(
                "Tipo de Accidente",
                _graph("dash-chart-tipo", 310),
                subtitle="Clasificación del tipo de colisión",
            ), xs=12, lg=4),
        ], className="g-3 mb-3"),

        # ── Fila 4: Mapa completo ──
        dbc.Row([
            dbc.Col(chart_card(
                "Mapa de Accidentes — EE.UU. 2022",
                _graph("dash-chart-mapa", 460),
                subtitle="Posición geográfica · color = fallecidos · OpenStreetMap",
            ), xs=12),
        ], className="g-3"),
    ])


@callback(
    Output("dash-kpi-row",       "children"),
    Output("dash-chart-estado",  "figure"),
    Output("dash-chart-mes",     "figure"),
    Output("dash-chart-hora",    "figure"),
    Output("dash-chart-clima",   "figure"),
    Output("dash-chart-causas",  "figure"),
    Output("dash-chart-tipo",    "figure"),
    Output("dash-chart-mapa",    "figure"),
    Input("dash-f-estado", "value"),
    Input("dash-f-mes",    "value"),
    Input("dash-f-clima",  "value"),
    Input("dash-f-tipo",   "value"),
)
def update_dashboard(estados, meses, climas, tipos):
    df = load_data()
    df = _filter_df(df, estados, meses, climas, tipos)

    # ── KPIs ──────────────────────────────────────────────────────────────
    # Métrica 1: total accidentes (filas; o conteo distinto de Numero de Caso)
    if "Numero de Caso" in df.columns:
        total_acc = df["Numero de Caso"].nunique()
    else:
        total_acc = len(df)
    # Métrica 2: total fallecidos
    total_dec  = int(df["Decesos"].sum()) if "Decesos" in df.columns else 0
    # Métrica 3: estados afectados
    n_estados  = df["Nombre de Estado"].nunique() if "Nombre de Estado" in df.columns else 0
    # Métrica 4: ciudades registradas
    n_ciudades = df["Nombre Ciudad"].nunique() if "Nombre Ciudad" in df.columns else 0

    kpi_children = [
        dbc.Col(kpi_card(fmt_number(total_acc),  "Total de Accidentes",  "🚗", "accent-red"),    xs=12, sm=6, lg=3),
        dbc.Col(kpi_card(fmt_number(total_dec),  "Total de Fallecidos",  "💀", "accent-orange"),  xs=12, sm=6, lg=3),
        dbc.Col(kpi_card(str(n_estados),          "Estados Afectados",    "🗺️", "accent-blue"),   xs=12, sm=6, lg=3),
        dbc.Col(kpi_card(fmt_number(n_ciudades),  "Ciudades Registradas", "🏙️", "accent-green"),  xs=12, sm=6, lg=3),
    ]

    empty = empty_figure("⚠️ Sin datos para los filtros seleccionados")
    if df.empty:
        return kpi_children, empty, empty, empty, empty, empty, empty, empty

    # ── 1. Top-10 Estados — barras horizontales ordenadas desc ───────────
    by_estado = accidents_by_state(df).head(10).sort_values("Accidentes")
    if by_estado.empty:
        fig_estado = empty
    else:
        fig_estado = go.Figure(go.Bar(
            x=by_estado["Accidentes"],
            y=by_estado["Nombre de Estado"],
            orientation="h",
            marker=dict(
                color=by_estado["Accidentes"],
                colorscale=[[0, "#bee3f8"], [1, "#2b6cb0"]],
                showscale=False,
            ),
            customdata=by_estado[["Decesos"]].values,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Accidentes: %{x:,}<br>"
                "Fallecidos: %{customdata[0]:,}"
                "<extra></extra>"
            ),
        ))
        apply_layout(fig_estado, height=300, margin=dict(l=10, r=20, t=10, b=10))
        fig_estado.update_xaxes(title="Accidentes", tickfont=dict(size=10))
        fig_estado.update_yaxes(title=None, tickfont=dict(size=11))

    # ── 2. Accidentes por Mes — línea con marcadores (eje = Mes) ────────
    by_mes = accidents_by_month(df)
    if by_mes.empty:
        fig_mes = empty
    else:
        fig_mes = go.Figure()
        fig_mes.add_scatter(
            x=by_mes["Nombre Mes"], y=by_mes["Accidentes"],
            name="Accidentes",
            mode="lines+markers",
            line=dict(color="#3182ce", width=3),
            marker=dict(size=8, color="#3182ce",
                         line=dict(width=2, color="white")),
            fill="tozeroy",
            fillcolor="rgba(49,130,206,0.08)",
            hovertemplate="<b>%{x}</b><br>Accidentes: %{y:,}<extra></extra>",
        )
        fig_mes.add_scatter(
            x=by_mes["Nombre Mes"], y=by_mes["Decesos"],
            name="Fallecidos",
            mode="lines+markers",
            line=dict(color="#e53e3e", width=2, dash="dot"),
            marker=dict(size=6, color="#e53e3e"),
            yaxis="y2",
            hovertemplate="<b>%{x}</b><br>Fallecidos: %{y:,}<extra></extra>",
        )
        fig_mes.update_layout(
            template=PLOTLY_TEMPLATE,
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter, sans-serif", size=11, color="#1a202c"),
            margin=dict(l=45, r=45, t=15, b=40),
            legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h",
                         y=1.1, x=0, font=dict(size=10)),
            xaxis=dict(gridcolor="#e2e8f0", tickangle=-30,
                        tickfont=dict(size=10), linecolor="#e2e8f0"),
            yaxis=dict(title="Accidentes", gridcolor="#e2e8f0",
                        titlefont=dict(size=11), tickfont=dict(size=10)),
            yaxis2=dict(title="Fallecidos", overlaying="y", side="right",
                         gridcolor="rgba(0,0,0,0)", titlefont=dict(size=11),
                         tickfont=dict(size=10)),
            hovermode="x unified",
            height=300,
        )

    # ── 3. Accidentes por Hora — columnas 0–23 con hora pico ──────────
    by_hora = accidents_by_hour(df)
    if by_hora.empty:
        fig_hora = empty
    else:
        hora_pico = int(by_hora.loc[by_hora["Accidentes"].idxmax(), "Hora"])
        colors_h = ["#e53e3e" if int(h) == hora_pico else "#bee3f8"
                    for h in by_hora["Hora"]]
        fig_hora = go.Figure(go.Bar(
            x=by_hora["Hora"],
            y=by_hora["Accidentes"],
            marker_color=colors_h,
            hovertemplate="Hora %{x}:00<br>Accidentes: %{y:,}<extra></extra>",
        ))
        pv = by_hora.loc[by_hora["Hora"] == hora_pico, "Accidentes"].values
        if len(pv):
            fig_hora.add_annotation(
                x=hora_pico, y=pv[0],
                text=f"Pico<br>{hora_pico:02d}:00",
                showarrow=True, arrowhead=2,
                arrowcolor="#718096",
                font=dict(color="#4a5568", size=9), ay=-36,
            )
        apply_layout(fig_hora, height=300, margin=dict(l=30, r=10, t=15, b=35))
        fig_hora.update_xaxes(
            title="Hora del día", tickmode="linear", dtick=4,
            tickfont=dict(size=10),
        )
        fig_hora.update_yaxes(title=None, tickfont=dict(size=10))

    # ── 4. Clima — donut ───────────────────────────────────────────
    by_clima = accidents_by_climate(df)
    if by_clima.empty:
        fig_clima = empty
    else:
        fig_clima = go.Figure(go.Pie(
            labels=by_clima["Clima"],
            values=by_clima["Accidentes"],
            hole=0.50,
            marker=dict(colors=_DONUT_COLORS,
                         line=dict(color="#ffffff", width=2)),
            textinfo="percent+label",
            textfont=dict(size=10),
            hovertemplate="<b>%{label}</b><br>Accidentes: %{value:,}<br>Porcentaje: %{percent}<extra></extra>",
            sort=True,
        ))
        fig_clima.update_layout(
            template=PLOTLY_TEMPLATE,
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter, sans-serif", size=11, color="#1a202c"),
            margin=dict(l=0, r=0, t=15, b=0),
            legend=dict(
                bgcolor="rgba(0,0,0,0)",
                font=dict(size=10),
                orientation="v",
                x=1.02, xanchor="left",
            ),
            height=310,
            annotations=[dict(
                text=f"{total_acc:,}<br><span style='font-size:10px;color:#718096'>accidentes</span>",
                x=0.5, y=0.5, font=dict(size=13, color="#1a202c"),
                showarrow=False,
            )],
        )

    # ── 5. Top-10 Causas — barras horizontales ──────────────────────
    by_causa = accidents_by_cause(df).head(10).sort_values("Accidentes")
    if by_causa.empty:
        fig_causas = empty
    else:
        fig_causas = go.Figure(go.Bar(
            x=by_causa["Accidentes"],
            y=by_causa["Causa del Accidente"],
            orientation="h",
            marker=dict(
                color=by_causa["Accidentes"],
                colorscale=[[0, "#feebc8"], [1, "#c05621"]],
                showscale=False,
            ),
            customdata=by_causa[["Decesos"]].values,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Accidentes: %{x:,}<br>"
                "Fallecidos: %{customdata[0]:,}"
                "<extra></extra>"
            ),
        ))
        apply_layout(fig_causas, height=310, margin=dict(l=10, r=20, t=10, b=10))
        fig_causas.update_xaxes(title="Accidentes", tickfont=dict(size=10))
        fig_causas.update_yaxes(title=None, tickfont=dict(size=10))

    # ── 6. Tipo de Accidente — barras ─────────────────────────────
    by_tipo = accidents_by_type(df).head(10).sort_values("Accidentes")
    if by_tipo.empty:
        fig_tipo = empty
    else:
        fig_tipo = go.Figure(go.Bar(
            x=by_tipo["Accidentes"],
            y=by_tipo["Tipo de Accidente"],
            orientation="h",
            marker=dict(
                color=by_tipo["Accidentes"],
                colorscale=[[0, "#faf5ff"], [1, "#553c9a"]],
                showscale=False,
            ),
            customdata=by_tipo[["Decesos"]].values,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Accidentes: %{x:,}<br>"
                "Fallecidos: %{customdata[0]:,}"
                "<extra></extra>"
            ),
        ))
        apply_layout(fig_tipo, height=310, margin=dict(l=10, r=20, t=10, b=10))
        fig_tipo.update_xaxes(title="Accidentes", tickfont=dict(size=10))
        fig_tipo.update_yaxes(title=None, tickfont=dict(size=10))

    # ── 7. Mapa completo — OpenStreetMap sin token ──────────────────
    _HOVER_COLS = {
        col: True
        for col in ["Nombre de Estado", "Nombre Ciudad", "Clima",
                    "Tipo de Accidente", "Decesos"]
        if col in df.columns
    }
    _HOVER_COLS.update({"Latitud": False, "Longitud": False})

    df_geo = df.dropna(subset=["Latitud", "Longitud"]).copy()
    if len(df_geo) > 4000:
        df_geo = df_geo.sample(4000, random_state=42)

    if df_geo.empty:
        fig_mapa = empty_figure("⚠️ Sin datos geográficos para los filtros aplicados")
    else:
        _dec_col = "Decesos" if "Decesos" in df_geo.columns else None
        fig_mapa = px.scatter_mapbox(
            df_geo,
            lat="Latitud",
            lon="Longitud",
            color=_dec_col,
            color_continuous_scale="OrRd",
            range_color=(0, df_geo[_dec_col].quantile(0.95))
                if _dec_col is not None else None,
            size_max=7,
            zoom=3.2,
            center={"lat": 39.5, "lon": -98.35},
            mapbox_style="open-street-map",
            hover_data=_HOVER_COLS,
            template=PLOTLY_TEMPLATE,
            opacity=0.75,
        )
        fig_mapa.update_traces(
            marker=dict(size=5),
            hovertemplate=(
                "<b>%{customdata[0]}</b> · %{customdata[1]}<br>"
                "Clima: %{customdata[2]}<br>"
                "Tipo: %{customdata[3]}<br>"
                "Fallecidos: %{customdata[4]}"
                "<extra></extra>"
            ) if len(_HOVER_COLS) >= 5 else None,
        )
        fig_mapa.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=0, b=0),
            height=460,
            coloraxis_colorbar=dict(
                title="Fallecidos",
                tickfont=dict(size=10, color="#4a5568"),
                titlefont=dict(size=11, color="#4a5568"),
                thickness=12, len=0.6,
            ),
            font=dict(family="Inter, sans-serif", size=11),
        )

    return (
        kpi_children,
        fig_estado, fig_mes, fig_hora,
        fig_clima, fig_causas, fig_tipo, fig_mapa,
    )
