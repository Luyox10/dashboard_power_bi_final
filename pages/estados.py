"""
pages/estados.py
FASE 4 — Análisis por estado: choropleth USA + top-15 barh accidentes + top-15 barh decesos.
"""

from dash import html, dcc, Input, Output, callback
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import plotly.express as px

from services.data_loader import load_data
from utils.aggregations import accidents_by_state
from utils.formatting import fmt_number, get_state_abbrev
from components.cards import chart_card, kpi_card
from components.charts import (
    choropleth_us, apply_layout, empty_figure, PLOTLY_TEMPLATE,
)


def _loading_graph(gid, height=420):
    return dcc.Loading(
        type="circle", color="#3182ce",
        children=dcc.Graph(
            id=gid,
            config={"displayModeBar": False, "responsive": True},
            style={"height": f"{height}px"},
        ),
    )


def layout() -> html.Div:
    return html.Div([
        html.Div(className="page-header", children=[
            html.H1("Análisis por Estado", className="page-header-title"),
            html.P(
                "Distribución geográfica de accidentes y decesos en los 50 estados de EE.UU. · 2022",
                className="page-header-subtitle",
            ),
        ]),
        # Ranking rápido (top 3)
        dbc.Row(id="est-ranking-row", className="g-3 mb-3"),
        # Mapa choropleth
        dbc.Row([
            dbc.Col(
                chart_card(
                    "Mapa de Calor — Accidentes por Estado",
                    _loading_graph("est-choropleth", 380),
                    subtitle="Intensidad = total de accidentes registrados",
                ),
                xs=12,
            ),
        ], className="g-3 mb-3"),
        # Top-15 barh + decesos
        dbc.Row([
            dbc.Col(
                chart_card(
                    "Top 15 Estados — Accidentes",
                    _loading_graph("est-bar-top", 430),
                    subtitle="Orden descendente por número de accidentes",
                ),
                xs=12, lg=6,
            ),
            dbc.Col(
                chart_card(
                    "Top 15 Estados — Fallecidos",
                    _loading_graph("est-bar-decesos", 430),
                    subtitle="Orden descendente por número de decesos",
                ),
                xs=12, lg=6,
            ),
        ], className="g-3 mb-3"),
        # Comparación: scatter accidentes vs fallecidos
        dbc.Row([
            dbc.Col(
                chart_card(
                    "Comparación entre Estados — Accidentes vs Fallecidos",
                    _loading_graph("est-scatter-comp", 400),
                    subtitle="Cada punto = un estado · tamaño = fallecidos · hover para detalles",
                ),
                xs=12,
            ),
        ], className="g-3"),
    ])


@callback(
    Output("est-choropleth", "figure"),
    Input("url", "pathname"),
)
def update_choropleth(_):
    df = load_data()
    data = accidents_by_state(df).copy()
    data["Abbrev"] = data["Nombre de Estado"].apply(get_state_abbrev)
    data["Accidentes_fmt"] = data["Accidentes"].apply(fmt_number)
    fig = choropleth_us(data, "Abbrev", "Accidentes", "")
    fig.update_traces(
        customdata=data[["Nombre de Estado", "Accidentes", "Decesos"]].values,
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>"
            "Accidentes: %{customdata[1]:,}<br>"
            "Fallecidos: %{customdata[2]:,}"
            "<extra></extra>"
        ),
    )
    fig.update_layout(
        height=380,
        geo=dict(
            bgcolor="rgba(0,0,0,0)",
            lakecolor="#ebf8ff",
            landcolor="#f7fafc",
            showlakes=True,
        ),
        coloraxis_colorbar=dict(
            title="Accidentes",
            tickfont=dict(size=10, color="#4a5568"),
            title_font=dict(size=11, color="#4a5568"),
            thickness=12, len=0.6,
        ),
    )
    return fig


@callback(
    Output("est-bar-top", "figure"),
    Input("url", "pathname"),
)
def update_bar_top(_):
    df = load_data()
    data = accidents_by_state(df).head(15).sort_values("Accidentes")
    if data.empty:
        return empty_figure()
    fig = go.Figure(go.Bar(
        x=data["Accidentes"],
        y=data["Nombre de Estado"],
        orientation="h",
        marker=dict(
            color=data["Accidentes"],
            colorscale=[[0, "#bee3f8"], [1, "#2b6cb0"]],
            showscale=False,
        ),
        customdata=data[["Decesos"]].values,
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Accidentes: %{x:,}<br>"
            "Fallecidos: %{customdata[0]:,}"
            "<extra></extra>"
        ),
    ))
    apply_layout(fig, height=430, margin=dict(l=10, r=20, t=10, b=40))
    fig.update_xaxes(title="Accidentes", tickfont=dict(size=10))
    fig.update_yaxes(title=None, tickfont=dict(size=11))
    return fig


@callback(
    Output("est-bar-decesos", "figure"),
    Input("url", "pathname"),
)
def update_bar_decesos(_):
    df = load_data()
    data = accidents_by_state(df).sort_values("Decesos", ascending=False).head(15)
    data = data.sort_values("Decesos")
    if data.empty:
        return empty_figure()
    fig = go.Figure(go.Bar(
        x=data["Decesos"],
        y=data["Nombre de Estado"],
        orientation="h",
        marker=dict(
            color=data["Decesos"],
            colorscale=[[0, "#feebc8"], [1, "#c05621"]],
            showscale=False,
        ),
        customdata=data[["Accidentes"]].values,
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Fallecidos: %{x:,}<br>"
            "Accidentes: %{customdata[0]:,}"
            "<extra></extra>"
        ),
    ))
    apply_layout(fig, height=430, margin=dict(l=10, r=20, t=10, b=40))
    fig.update_xaxes(title="Fallecidos", tickfont=dict(size=10))
    fig.update_yaxes(title=None, tickfont=dict(size=11))
    return fig


@callback(
    Output("est-ranking-row", "children"),
    Input("url", "pathname"),
)
def update_ranking(_):
    df = load_data()
    data = accidents_by_state(df)
    if data.empty:
        return []
    accents = ["accent-red", "accent-blue", "accent-green"]
    medals = ["🥇", "🥈", "🥉"]
    cols = []
    for i, (_, row) in enumerate(data.head(3).iterrows()):
        cols.append(dbc.Col(
            kpi_card(
                value=fmt_number(int(row["Accidentes"])),
                label=f"{medals[i]} #{i+1} — {row['Nombre de Estado']}",
                icon="🗺️",
                accent=accents[i],
                delta=f"{fmt_number(int(row['Decesos']))} fallecidos",
                delta_positive=False,
            ),
            xs=12, md=4,
        ))
    return cols


@callback(
    Output("est-scatter-comp", "figure"),
    Input("url", "pathname"),
)
def update_scatter_comp(_):
    df = load_data()
    data = accidents_by_state(df).copy()
    if data.empty:
        return empty_figure()
    data["Tasa fallecidos"] = (data["Decesos"] / data["Accidentes"] * 100).round(2)
    fig = px.scatter(
        data,
        x="Accidentes",
        y="Decesos",
        size="Accidentes",
        color="Tasa fallecidos",
        color_continuous_scale="OrRd",
        text="Nombre de Estado",
        template=PLOTLY_TEMPLATE,
        hover_data={"Nombre de Estado": True, "Accidentes": True,
                    "Decesos": True, "Tasa fallecidos": True},
    )
    fig.update_traces(
        textposition="top center",
        textfont=dict(size=9),
        marker=dict(opacity=0.8, line=dict(width=1, color="white")),
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>"
            "Accidentes: %{x:,}<br>"
            "Fallecidos: %{y:,}<br>"
            "Tasa: %{customdata[3]:.1f}%"
            "<extra></extra>"
        ),
    )
    apply_layout(fig, height=400, margin=dict(l=50, r=20, t=20, b=50))
    fig.update_xaxes(title="Total de Accidentes", tickfont=dict(size=10), gridcolor="#e2e8f0")
    fig.update_yaxes(title="Total de Fallecidos", tickfont=dict(size=10), gridcolor="#e2e8f0")
    fig.update_layout(
        coloraxis_colorbar=dict(
            title="Tasa fall. %",
            tickfont=dict(size=9, color="#4a5568"),
            title_font=dict(size=10, color="#4a5568"),
            thickness=10, len=0.5,
        ),
        showlegend=False,
    )
    return fig
