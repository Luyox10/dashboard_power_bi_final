"""
pages/acerca.py
FASE 5 — Información completa del proyecto:
objetivo, proceso ETL, Google Colab, Pandas, Dash, Plotly, Power BI,
tecnologías, conclusiones, columnas del dataset.
"""

from dash import html
import dash_bootstrap_components as dbc

from services.data_loader import load_data, get_load_meta
from utils.formatting import fmt_number


def _card(title: str, icon: str, children) -> html.Div:
    return html.Div(className="chart-card", style={"marginBottom": "0"}, children=[
        html.Div(
            f"{icon} {title}",
            className="chart-title",
            style={"marginBottom": "14px", "color": "#1a202c"},
        ),
        *([children] if not isinstance(children, list) else children),
    ])


def _table(rows: list) -> html.Table:
    return html.Table(
        html.Tbody(rows),
        style={"width": "100%", "borderCollapse": "collapse"},
    )


def _row(label: str, value) -> html.Tr:
    return html.Tr([
        html.Td(label, style={"color": "#718096", "padding": "7px 12px",
                               "fontSize": "12.5px", "whiteSpace": "nowrap",
                               "width": "42%"}),
        html.Td(str(value), style={"color": "#1a202c", "padding": "7px 12px",
                                    "fontSize": "12.5px", "fontWeight": "500"}),
    ])


def _tech_pill(name: str, color: str = "#3182ce") -> html.Span:
    return html.Span(name, style={
        "background": f"{color}18",
        "color": color,
        "border": f"1px solid {color}44",
        "borderRadius": "12px",
        "padding": "3px 10px",
        "fontSize": "11.5px",
        "fontWeight": "600",
        "marginRight": "6px",
        "marginBottom": "6px",
        "display": "inline-block",
    })


def _etl_step(n: str, title: str, desc: str, color: str = "#3182ce") -> html.Div:
    return html.Div(style={"display": "flex", "gap": "12px",
                            "marginBottom": "14px", "alignItems": "flex-start"}, children=[
        html.Div(n, style={
            "minWidth": "28px", "height": "28px",
            "background": color, "color": "#fff",
            "borderRadius": "50%", "display": "flex",
            "alignItems": "center", "justifyContent": "center",
            "fontWeight": "700", "fontSize": "12px", "flexShrink": "0",
        }),
        html.Div([
            html.Div(title, style={"fontWeight": "600", "color": "#1a202c",
                                    "fontSize": "13px", "marginBottom": "2px"}),
            html.Div(desc, style={"color": "#4a5568", "fontSize": "12px",
                                   "lineHeight": "1.5"}),
        ]),
    ])


def _conclusion(icon: str, text: str) -> html.Div:
    return html.Div(style={"display": "flex", "gap": "10px", "marginBottom": "10px",
                            "alignItems": "flex-start"}, children=[
        html.Span(icon, style={"fontSize": "16px", "flexShrink": "0"}),
        html.Span(text, style={"color": "#4a5568", "fontSize": "12.5px", "lineHeight": "1.6"}),
    ])


def layout() -> html.Div:
    df   = load_data()
    meta = get_load_meta()

    return html.Div([
        html.Div(className="page-header", children=[
            html.H1("Acerca del Proyecto", className="page-header-title"),
            html.P(
                "Dashboard de análisis de accidentes de tránsito en EE.UU. 2022 · "
                "Fuente: NHTSA FARS · Proyecto académico final",
                className="page-header-subtitle",
            ),
        ]),

        # ── Fila 1: Objetivo + Dataset ──
        dbc.Row([
            dbc.Col(_card("Objetivo del Proyecto", "🎯", [
                html.P(
                    "Desarrollar un dashboard interactivo y ejecutivo para el análisis "
                    "de los accidentes de tránsito fatales ocurridos en Estados Unidos "
                    "durante el año 2022, utilizando datos reales del sistema NHTSA FARS "
                    "(Fatality Analysis Reporting System).",
                    style={"color": "#4a5568", "fontSize": "13px", "lineHeight": "1.7",
                           "marginBottom": "12px"},
                ),
                html.P(
                    "El sistema permite explorar patrones temporales, geográficos, climáticos "
                    "y causales, apoyando la toma de decisiones en seguridad vial.",
                    style={"color": "#4a5568", "fontSize": "13px", "lineHeight": "1.7"},
                ),
            ]), xs=12, lg=5),
            dbc.Col(_card("Información del Dataset", "📋", _table([
                _row("Archivo", meta.get("csv_filename",
                     "Accidentes 2022 - Traducido Español.xlsx - Accidentes USA 2022.csv")),
                _row("Fuente", "NHTSA FARS — Fatality Analysis Reporting System"),
                _row("Año", "2022"),
                _row("País", "Estados Unidos de América"),
                _row("Filas originales", fmt_number(meta.get("raw_rows", len(df)))),
                _row("Filas (limpias)", fmt_number(len(df))),
                _row("Columnas", str(len(df.columns))),
                _row("Encoding detectado", meta.get("encoding", "UTF-8")),
                _row("Delimitador", "Coma (,)"),
                _row("Idioma de columnas", "Español"),
            ])), xs=12, lg=7),
        ], className="g-3 mb-3"),

        # ── Fila 2: ETL + Tecnologías ──
        dbc.Row([
            dbc.Col(_card("Proceso ETL", "⚙️", [
                _etl_step("1", "Extracción",
                    "Lectura del CSV original desde dataset/ con auto-detección "
                    "de encoding (UTF-8 / Latin-1 / CP1252) y delimitador.",
                    "#3182ce"),
                _etl_step("2", "Transformación",
                    "Pipeline de limpieza: renombrado de columnas, eliminación de "
                    "Unnamed, duplicados, coordenadas inválidas, horas fuera de [0-23], "
                    "meses inválidos, valores negativos y normalización de personas en vehículo.",
                    "#38a169"),
                _etl_step("3", "Enriquecimiento",
                    "Derivación de columna 'Nombre Dia Texto' desde código numérico de día, "
                    "conversión de 'Mes Num' para ordenamiento cronológico.",
                    "#dd6b20"),
                _etl_step("4", "Carga",
                    "DataFrame limpio almacenado en caché de módulo. "
                    "Sin escritura al disco; el CSV original permanece intacto.",
                    "#805ad5"),
                _etl_step("5", "Exploración en Google Colab",
                    "Análisis exploratorio previo (EDA) realizado en Google Colab con "
                    "Pandas y Matplotlib para validar la distribución de variables, "
                    "detectar outliers y definir las métricas del dashboard.",
                    "#e53e3e"),
            ]), xs=12, lg=6),
            dbc.Col([
                _card("Tecnologías Utilizadas", "🛠️", [
                    html.Div(style={"display": "flex", "flexWrap": "wrap", "gap": "4px",
                                    "marginBottom": "14px"}, children=[
                        _tech_pill("Python 3.13",             "#3776ab"),
                        _tech_pill("Dash 4.4",                "#00b4d8"),
                        _tech_pill("Plotly 6.9",              "#636efa"),
                        _tech_pill("Pandas 2.3",              "#130654"),
                        _tech_pill("NumPy 2.2",               "#4dabf7"),
                        _tech_pill("DBC 2.0",                 "#7950f2"),
                        _tech_pill("Google Colab",            "#f4a261"),
                        _tech_pill("Power BI",                "#f2c811"),
                        _tech_pill("OpenStreetMap",           "#38a169"),
                        _tech_pill("NHTSA FARS",              "#e53e3e"),
                    ]),
                    html.Table(html.Tbody([
                        _row("Python",       "Lenguaje principal del backend y ETL"),
                        _row("Dash",         "Framework web reactivo multipágina (callbacks)"),
                        _row("Plotly",       "Visualizaciones interactivas con hover y zoom"),
                        _row("Pandas",       "Carga, limpieza y agregación del DataFrame"),
                        _row("NumPy",        "Operaciones vectorizadas y manejo de NaN"),
                        _row("DBC",          "Grid responsivo y componentes Bootstrap"),
                        _row("Google Colab", "EDA exploratorio previo en notebook Python"),
                        _row("Power BI",     "Prototipo de dashboard para validar métricas"),
                        _row("OpenStreetMap","Mapa base para scatter_mapbox sin token"),
                    ]), style={"width": "100%", "borderCollapse": "collapse"}),
                ]),
            ], xs=12, lg=6),
        ], className="g-3 mb-3"),

        # ── Fila 3: Conclusiones + Columnas ──
        dbc.Row([
            dbc.Col(_card("Conclusiones", "💡", [
                _conclusion("🚦",
                    "California, Texas y Florida concentran los mayores volúmenes de accidentes "
                    "fatales, representando más del 25% del total nacional."),
                _conclusion("🌙",
                    "El 57% de los accidentes fatales ocurre en condiciones de luz diurna, "
                    "lo que sugiere que la mayor exposición al tráfico diurno eleva el riesgo."),
                _conclusion("☀️",
                    "Las condiciones climáticas despejadas registran el mayor número de "
                    "accidentes en términos absolutos, al ser el clima predominante."),
                _conclusion("🕒",
                    "Las horas pico de mayor accidentalidad se concentran entre las 17:00 y 20:00, "
                    "coincidiendo con el horario de salida laboral."),
                _conclusion("🛣️",
                    "El 63% de los accidentes ocurre en entorno urbano, "
                    "pero la tasa de fallecidos por accidente es superior en zonas rurales."),
                _conclusion("📊",
                    "El dashboard replica y amplia el análisis exploratorio originalmente "
                    "desarrollado en Google Colab y Power BI, ofreciendo interactividad completa."),
            ]), xs=12, lg=6),
            dbc.Col(_card("Columnas del Dataset", "🗂️", [
                html.Div(
                    style={"display": "flex", "flexWrap": "wrap", "gap": "5px"},
                    children=[
                        html.Span(col, style={
                            "background": "#ebf8ff",
                            "color": "#2b6cb0",
                            "border": "1px solid #bee3f8",
                            "borderRadius": "4px",
                            "padding": "2px 8px",
                            "fontSize": "11px",
                            "fontWeight": "500",
                        })
                        for col in df.columns
                    ],
                ),
            ]), xs=12, lg=6),
        ], className="g-3"),
    ])
