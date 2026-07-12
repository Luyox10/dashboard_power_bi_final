"""
pages/clima.py
FASE 4 — Clima y condiciones de luz.
Gráficos: barh clima (acc+dec) | donut luz | barh decesos por clima | barh decesos por luz.
"""

from dash import html, dcc, Input, Output, callback
import dash_bootstrap_components as dbc
import plotly.graph_objects as go

from services.data_loader import load_data
from utils.aggregations import accidents_by_climate, accidents_by_light
from components.cards import chart_card
from components.charts import apply_layout, empty_figure, PLOTLY_TEMPLATE

_DONUT_COLORS = [
    "#3182ce", "#38a169", "#dd6b20", "#805ad5",
    "#2b6cb0", "#d69e2e", "#319795", "#e53e3e",
    "#718096", "#b7791f",
]


def _lg(gid, height=360):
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
            html.H1("Clima y Condiciones Ambientales", className="page-header-title"),
            html.P(
                "Impacto del clima y la iluminación en la frecuencia y gravedad de accidentes · 2022",
                className="page-header-subtitle",
            ),
        ]),
        dbc.Row([
            dbc.Col(
                chart_card(
                    "Accidentes por Condición Climática",
                    _lg("clim-bar-clima", 360),
                    subtitle="Total de accidentes · barras horizontales",
                ),
                xs=12, lg=7,
            ),
            dbc.Col(
                chart_card(
                    "Distribución de Condición de Luz",
                    _lg("clim-donut-luz", 360),
                    subtitle="Proporción porcentual · donut",
                ),
                xs=12, lg=5,
            ),
        ], className="g-3 mb-3"),
        dbc.Row([
            dbc.Col(
                chart_card(
                    "Fallecidos por Condición Climática",
                    _lg("clim-bar-decesos-clima", 340),
                    subtitle="Decesos totales por condición del tiempo",
                ),
                xs=12, lg=6,
            ),
            dbc.Col(
                chart_card(
                    "Fallecidos por Condición de Luz",
                    _lg("clim-bar-decesos-luz", 340),
                    subtitle="Decesos totales por condición de iluminación",
                ),
                xs=12, lg=6,
            ),
        ], className="g-3"),
    ])


@callback(Output("clim-bar-clima", "figure"), Input("url", "pathname"))
def update_clima_bar(_):
    df = load_data()
    data = accidents_by_climate(df).sort_values("Accidentes")
    if data.empty:
        return empty_figure()
    fig = go.Figure(go.Bar(
        x=data["Accidentes"],
        y=data["Clima"],
        orientation="h",
        marker=dict(
            color=data["Accidentes"],
            colorscale=[[0, "#ebf8ff"], [1, "#2b6cb0"]],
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
    apply_layout(fig, height=360, margin=dict(l=10, r=20, t=10, b=40))
    fig.update_xaxes(title="Accidentes", tickfont=dict(size=10))
    fig.update_yaxes(title=None, tickfont=dict(size=11))
    return fig


@callback(Output("clim-donut-luz", "figure"), Input("url", "pathname"))
def update_luz_donut(_):
    df = load_data()
    data = accidents_by_light(df)
    if data.empty:
        return empty_figure()
    total = int(data["Accidentes"].sum())
    fig = go.Figure(go.Pie(
        labels=data["Luz"],
        values=data["Accidentes"],
        hole=0.50,
        marker=dict(colors=_DONUT_COLORS, line=dict(color="#ffffff", width=2)),
        textinfo="percent+label",
        textfont=dict(size=10),
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Accidentes: %{value:,}<br>"
            "Porcentaje: %{percent}"
            "<extra></extra>"
        ),
        sort=True,
    ))
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", size=11, color="#1a202c"),
        margin=dict(l=0, r=0, t=15, b=0),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=10),
                     orientation="v", x=1.02, xanchor="left"),
        height=360,
        annotations=[dict(
            text=f"{total:,}<br><span style='font-size:9px;color:#718096'>accidentes</span>",
            x=0.5, y=0.5, font=dict(size=12, color="#1a202c"), showarrow=False,
        )],
    )
    return fig


@callback(Output("clim-bar-decesos-clima", "figure"), Input("url", "pathname"))
def update_clima_decesos(_):
    df = load_data()
    data = accidents_by_climate(df).sort_values("Decesos")
    if data.empty:
        return empty_figure()
    fig = go.Figure(go.Bar(
        x=data["Decesos"],
        y=data["Clima"],
        orientation="h",
        marker=dict(
            color=data["Decesos"],
            colorscale=[[0, "#fffaf0"], [1, "#c05621"]],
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
    apply_layout(fig, height=340, margin=dict(l=10, r=20, t=10, b=40))
    fig.update_xaxes(title="Fallecidos", tickfont=dict(size=10))
    fig.update_yaxes(title=None, tickfont=dict(size=11))
    return fig


@callback(Output("clim-bar-decesos-luz", "figure"), Input("url", "pathname"))
def update_luz_decesos(_):
    df = load_data()
    data = accidents_by_light(df).sort_values("Decesos")
    if data.empty:
        return empty_figure()
    fig = go.Figure(go.Bar(
        x=data["Decesos"],
        y=data["Luz"],
        orientation="h",
        marker=dict(
            color=data["Decesos"],
            colorscale=[[0, "#faf5ff"], [1, "#553c9a"]],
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
    apply_layout(fig, height=340, margin=dict(l=10, r=20, t=10, b=40))
    fig.update_xaxes(title="Fallecidos", tickfont=dict(size=10))
    fig.update_yaxes(title=None, tickfont=dict(size=11))
    return fig
