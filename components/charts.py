"""
components/charts.py
Configuración global de Plotly y helpers para crear figuras consistentes.
"""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

PLOTLY_TEMPLATE = "plotly_white"

PALETTE = [
    "#3182ce", "#e53e3e", "#38a169", "#dd6b20",
    "#805ad5", "#2b6cb0", "#d69e2e", "#319795",
]

LAYOUT_DEFAULTS = dict(
    template=PLOTLY_TEMPLATE,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", size=12, color="#1a202c"),
    margin=dict(l=40, r=20, t=30, b=40),
    legend=dict(
        bgcolor="rgba(0,0,0,0)",
        font=dict(size=11, color="#4a5568"),
    ),
    xaxis=dict(gridcolor="#e2e8f0", zerolinecolor="#e2e8f0", linecolor="#e2e8f0"),
    yaxis=dict(gridcolor="#e2e8f0", zerolinecolor="#e2e8f0", linecolor="#e2e8f0"),
)


def apply_layout(fig: go.Figure, **kwargs) -> go.Figure:
    """Aplica los defaults de layout + overrides."""
    combined = {**LAYOUT_DEFAULTS, **kwargs}
    fig.update_layout(**combined)
    return fig


def empty_figure(message: str = "Sin datos disponibles") -> go.Figure:
    """Figura vacía con mensaje centrado."""
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        xref="paper", yref="paper",
        x=0.5, y=0.5,
        showarrow=False,
        font=dict(size=14, color="#718096"),
    )
    apply_layout(fig)
    return fig


def bar_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str = "",
    color: str = "#e63946",
    orientation: str = "v",
    top_n: int | None = None,
) -> go.Figure:
    if df.empty:
        return empty_figure()
    data = df.head(top_n) if top_n else df
    fig = px.bar(
        data, x=x, y=y, title=title,
        orientation=orientation,
        color_discrete_sequence=[color],
        template=PLOTLY_TEMPLATE,
    )
    apply_layout(fig, title=dict(text=title, font=dict(size=14)))
    return fig


def line_chart(
    df: pd.DataFrame,
    x: str,
    y: str | list,
    title: str = "",
    colors: list | None = None,
) -> go.Figure:
    if df.empty:
        return empty_figure()
    cols = y if isinstance(y, list) else [y]
    color_seq = colors or PALETTE
    fig = px.line(
        df, x=x, y=cols, title=title,
        color_discrete_sequence=color_seq,
        template=PLOTLY_TEMPLATE,
        markers=True,
    )
    apply_layout(fig, title=dict(text=title, font=dict(size=14)))
    return fig


def pie_chart(
    df: pd.DataFrame,
    names: str,
    values: str,
    title: str = "",
    hole: float = 0.45,
) -> go.Figure:
    if df.empty:
        return empty_figure()
    fig = px.pie(
        df, names=names, values=values,
        title=title, hole=hole,
        color_discrete_sequence=PALETTE,
        template=PLOTLY_TEMPLATE,
    )
    apply_layout(fig, title=dict(text=title, font=dict(size=14)))
    fig.update_traces(textposition="inside", textinfo="percent+label")
    return fig


def choropleth_us(
    df: pd.DataFrame,
    locations: str,
    color: str,
    title: str = "",
    color_scale: str = "Reds",
) -> go.Figure:
    if df.empty:
        return empty_figure()
    fig = px.choropleth(
        df,
        locations=locations,
        locationmode="USA-states",
        color=color,
        scope="usa",
        title=title,
        color_continuous_scale=color_scale,
        template=PLOTLY_TEMPLATE,
    )
    apply_layout(
        fig,
        title=dict(text=title, font=dict(size=14)),
        geo=dict(
            bgcolor="rgba(0,0,0,0)",
            lakecolor="#ebf8ff",
            landcolor="#f7fafc",
            showlakes=True,
        ),
    )
    return fig
