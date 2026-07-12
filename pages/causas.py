"""
pages/causas.py
FASE 5 — Causas, tipos, zona de trabajo y rural/urbano.
Fila 1: top-15 causas (barh) | top-10 tipos (barh)
Fila 2: día semana (barv) | zona de trabajo (barh) | rural-urbano (donut)
"""

from dash import html, dcc, Input, Output, callback
import dash_bootstrap_components as dbc
import plotly.graph_objects as go

from services.data_loader import load_data
from utils.aggregations import (
    accidents_by_cause, accidents_by_type, accidents_by_day_of_week,
    accidents_by_work_zone, accidents_by_urban_rural,
)
from components.cards import chart_card
from components.charts import apply_layout, empty_figure, PLOTLY_TEMPLATE

_DONUT_COLORS = ["#3182ce", "#38a169", "#dd6b20", "#805ad5", "#319795"]


def _lg(gid, height=420):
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
            html.H1("Causas y Tipos de Accidente", className="page-header-title"),
            html.P(
                "Análisis de causas, tipos, zona de trabajo y entorno urbano/rural · 2022",
                className="page-header-subtitle",
            ),
        ]),
        # Fila 1: causas + tipos
        dbc.Row([
            dbc.Col(
                chart_card(
                    "Top 15 Causas de Accidente",
                    _lg("caus-bar-causas", 440),
                    subtitle="Causa del primer evento del accidente",
                ),
                xs=12, lg=6,
            ),
            dbc.Col(
                chart_card(
                    "Top 10 Tipos de Accidente",
                    _lg("caus-bar-tipos", 440),
                    subtitle="Clasificación del tipo de colisión",
                ),
                xs=12, lg=6,
            ),
        ], className="g-3 mb-3"),
        # Fila 2: día semana | zona trabajo | rural-urbano
        dbc.Row([
            dbc.Col(
                chart_card(
                    "Accidentes por Día de la Semana",
                    _lg("caus-bar-dia", 300),
                    subtitle="Fines de semana destacados en rojo",
                ),
                xs=12, lg=5,
            ),
            dbc.Col(
                chart_card(
                    "Zona de Trabajo",
                    _lg("caus-bar-zona", 300),
                    subtitle="Accidentes en zona de construcción/trabajo",
                ),
                xs=12, lg=4,
            ),
            dbc.Col(
                chart_card(
                    "Rural vs Urbano",
                    _lg("caus-donut-urbano", 300),
                    subtitle="Distribución por entorno de ocurrencia",
                ),
                xs=12, lg=3,
            ),
        ], className="g-3"),
    ])


@callback(Output("caus-bar-causas", "figure"), Input("url", "pathname"))
def update_causas(_):
    df = load_data()
    data = accidents_by_cause(df).head(15).sort_values("Accidentes")
    if data.empty:
        return empty_figure()
    fig = go.Figure(go.Bar(
        x=data["Accidentes"],
        y=data["Causa del Accidente"],
        orientation="h",
        marker=dict(
            color=data["Accidentes"],
            colorscale=[[0, "#fff5f5"], [1, "#c53030"]],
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
    apply_layout(fig, height=440, margin=dict(l=10, r=20, t=10, b=40))
    fig.update_xaxes(title="Accidentes", tickfont=dict(size=10))
    fig.update_yaxes(title=None, tickfont=dict(size=10))
    return fig


@callback(Output("caus-bar-tipos", "figure"), Input("url", "pathname"))
def update_tipos(_):
    df = load_data()
    data = accidents_by_type(df).head(10).sort_values("Accidentes")
    if data.empty:
        return empty_figure()
    fig = go.Figure(go.Bar(
        x=data["Accidentes"],
        y=data["Tipo de Accidente"],
        orientation="h",
        marker=dict(
            color=data["Accidentes"],
            colorscale=[[0, "#f0fff4"], [1, "#276749"]],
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
    apply_layout(fig, height=440, margin=dict(l=10, r=20, t=10, b=40))
    fig.update_xaxes(title="Accidentes", tickfont=dict(size=10))
    fig.update_yaxes(title=None, tickfont=dict(size=10))
    return fig


@callback(Output("caus-bar-dia", "figure"), Input("url", "pathname"))
def update_dia(_):
    df = load_data()
    data = accidents_by_day_of_week(df)
    if data.empty:
        return empty_figure()
    colors = [
        "#e53e3e" if d in ("Sábado", "Domingo") else "#bee3f8"
        for d in data["Nombre Dia Texto"]
    ]
    fig = go.Figure(go.Bar(
        x=data["Nombre Dia Texto"],
        y=data["Accidentes"],
        marker_color=colors,
        hovertemplate="<b>%{x}</b><br>Accidentes: %{y:,}<extra></extra>",
    ))
    apply_layout(fig, height=300, margin=dict(l=40, r=20, t=15, b=40))
    fig.update_xaxes(title=None, tickfont=dict(size=11))
    fig.update_yaxes(title="Accidentes", tickfont=dict(size=10))
    fig.add_annotation(
        text="Fin de semana", xref="paper", yref="paper",
        x=0.98, y=0.97, showarrow=False,
        font=dict(size=10, color="#e53e3e"),
        align="right",
    )
    return fig


@callback(Output("caus-bar-zona", "figure"), Input("url", "pathname"))
def update_zona(_):
    df = load_data()
    data = accidents_by_work_zone(df).sort_values("Accidentes")
    if data.empty:
        return empty_figure("Sin datos de Zona de Trabajo")
    col = "Zona de Trabajo"
    fig = go.Figure(go.Bar(
        x=data["Accidentes"],
        y=data[col],
        orientation="h",
        marker=dict(
            color=data["Accidentes"],
            colorscale=[[0, "#fefcbf"], [1, "#d69e2e"]],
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
    apply_layout(fig, height=300, margin=dict(l=10, r=20, t=10, b=40))
    fig.update_xaxes(title="Accidentes", tickfont=dict(size=10))
    fig.update_yaxes(title=None, tickfont=dict(size=10))
    return fig


@callback(Output("caus-donut-urbano", "figure"), Input("url", "pathname"))
def update_urbano(_):
    df = load_data()
    data = accidents_by_urban_rural(df)
    col = "Rural o Urbano" if "Rural o Urbano" in data.columns else data.columns[0]
    if data.empty:
        return empty_figure("Sin datos de Rural/Urbano")
    total = int(data["Accidentes"].sum())
    fig = go.Figure(go.Pie(
        labels=data[col],
        values=data["Accidentes"],
        hole=0.50,
        marker=dict(
            colors=["#3182ce", "#38a169", "#dd6b20", "#805ad5"],
            line=dict(color="#ffffff", width=2),
        ),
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
        margin=dict(l=0, r=0, t=10, b=0),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=10),
                    orientation="v", x=1.02, xanchor="left"),
        height=300,
        annotations=[dict(
            text=f"{total:,}<br><span style='font-size:9px;color:#718096'>total</span>",
            x=0.5, y=0.5, font=dict(size=11, color="#1a202c"), showarrow=False,
        )],
    )
    return fig
