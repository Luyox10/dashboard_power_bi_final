"""
pages/dataset.py
Exploración interactiva + panel completo de calidad del dataset.
"""

from dash import html, dcc, Input, Output, callback, dash_table
import dash_bootstrap_components as dbc

from services.data_loader import load_data
from services.data_quality import full_quality_report
from utils.formatting import fmt_number

_COLS_DISPLAY = [
    "Numero de Caso", "Nombre de Estado", "Nombre Mes", "Nombre Dia Texto",
    "Hora", "Decesos", "Peatones", "Vehiculos automotores",
    "Clima", "Luz", "Causa del Accidente", "Tipo de Accidente",
    "Rural o Urbano", "Latitud", "Longitud",
]

# Colores semáforo para badges
_BADGE = {
    "ok":      {"background": "#f0fff4", "color": "#276749", "border": "#9ae6b4"},
    "warning": {"background": "#fffaf0", "color": "#c05621", "border": "#fbd38d"},
    "fix":     {"background": "#ebf8ff", "color": "#2b6cb0", "border": "#bee3f8"},
    "info":    {"background": "#f7fafc", "color": "#718096", "border": "#e2e8f0"},
    "error":   {"background": "#fff5f5", "color": "#c53030", "border": "#feb2b2"},
}


# ── Helpers de UI ─────────────────────────────────────────────────────────────

def _badge(text: str, kind: str = "ok") -> html.Span:
    s = _BADGE.get(kind, _BADGE["info"])
    return html.Span(text, style={
        "background": s["background"], "color": s["color"],
        "border": f"1px solid {s['border']}",
        "borderRadius": "12px", "padding": "2px 9px",
        "fontSize": "11px", "fontWeight": "600",
    })


def _info_row(label: str, value, badge: str | None = None) -> html.Tr:
    cells = [
        html.Td(label, style={"color": "#718096", "padding": "7px 12px", "fontSize": "12.5px", "whiteSpace": "nowrap"}),
        html.Td(
            [html.Span(str(value)), html.Span(" "), _badge(badge, "ok")] if badge else str(value),
            style={"color": "#1a202c", "padding": "7px 12px", "fontSize": "12.5px", "fontWeight": "500"},
        ),
    ]
    return html.Tr(cells)


def _section(title: str, children, icon: str = "") -> html.Div:
    return html.Div(className="chart-card", style={"marginBottom": "16px", "background": "#ffffff"}, children=[
        html.Div(f"{icon} {title}".strip(), className="chart-title",
                 style={"marginBottom": "14px", "color": "#1a202c"}),
        *([children] if not isinstance(children, list) else children),
    ])


def _small_table(df_data, columns: list[str]) -> dash_table.DataTable:
    return dash_table.DataTable(
        columns=[{"name": c, "id": c} for c in columns],
        data=df_data[columns].to_dict("records"),
        page_size=10,
        style_table={"overflowX": "auto"},
        style_header={
            "backgroundColor": "#f7fafc", "color": "#718096",
            "fontWeight": "700", "fontSize": "10.5px",
            "border": "1px solid #e2e8f0", "textTransform": "uppercase",
            "padding": "8px 12px",
        },
        style_cell={
            "backgroundColor": "#ffffff", "color": "#1a202c",
            "border": "1px solid #edf2f7", "fontSize": "12.5px", "padding": "7px 12px",
        },
        style_data_conditional=[{"if": {"row_index": "odd"}, "backgroundColor": "#f7fafc"}],
    )


# ── Layout principal ──────────────────────────────────────────────────────────

def layout() -> html.Div:
    df = load_data()
    report = full_quality_report()
    meta = report.get("meta", {})
    csv_name = meta.get("csv_filename",
                        "Accidentes 2022 - Traducido Español.xlsx - Accidentes USA 2022.csv")

    return html.Div([
        html.Div(className="page-header", children=[
            html.H1("Dataset & Calidad de Datos", className="page-header-title"),
            html.P(
                f"{csv_name}  ·  {fmt_number(len(df))} registros limpios  ·  "
                f"{len(df.columns)} columnas  ·  Fuente: NHTSA FARS",
                className="page-header-subtitle",
            ),
        ]),

        # Tabs: Calidad | Vista previa
        dbc.Tabs([
            dbc.Tab(label="📋 Reporte de Calidad", tab_id="tab-calidad"),
            dbc.Tab(label="🗃️ Vista Previa",       tab_id="tab-tabla"),
        ], id="ds-tabs", active_tab="tab-calidad", className="mb-3"),

        html.Div(id="ds-tab-content", children=_render_quality(report, df)),
    ])


# ── Render de calidad ─────────────────────────────────────────────────────────

def _render_quality(report: dict, df) -> list:
    meta      = report["meta"]
    shape     = report["shape"]
    dupes     = report["duplicates"]
    coords    = report["coordinates"]
    hours     = report["hours"]
    months    = report["months"]
    nulls_o   = report["nulls_orig"]
    nulls_c   = report["nulls_clean"]
    dtypes    = report["dtypes"]
    negatives = report["negatives"]
    empty_c   = report["empty_cols"]
    col_names = report["col_names"]
    clog      = report["cleaning_log"]

    delim_label = {"," : "Coma (,)", ";": "Punto y coma (;)", "\t": "Tabulador", "|": "Pipe (|)"}

    # ── KPI badges fila superior
    kpi_row = dbc.Row([
        dbc.Col(_kpi_badge("Filas (orig.)",  fmt_number(shape["diff_filas"] + len(df)), "info"), xs=6, md=3),
        dbc.Col(_kpi_badge("Filas (limpias)", fmt_number(len(df)), "ok"), xs=6, md=3),
        dbc.Col(_kpi_badge("Columnas",       str(col_names["total"]), "info"), xs=6, md=3),
        dbc.Col(_kpi_badge("Duplicados",     fmt_number(dupes["total"]),
                            "warning" if dupes["total"] > 0 else "ok"), xs=6, md=3),
    ], className="g-2 mb-3")

    # ── Sección: Información de carga
    carga = _section("Información de Carga del Archivo", [
        html.Table(html.Tbody([
            _info_row("Archivo detectado",  meta.get("csv_filename", "—")),
            _info_row("Ruta completa",       meta.get("csv_path", "—")),
            _info_row("Encoding detectado",  meta.get("encoding", "—")),
            _info_row("Delimitador",         delim_label.get(meta.get("delimiter", ""), meta.get("delimiter", "—"))),
            _info_row("Filas originales",    fmt_number(meta.get("raw_rows", 0))),
            _info_row("Columnas originales", str(meta.get("raw_cols", 0))),
        ]), style={"width": "100%", "borderCollapse": "collapse"}),
    ], icon="📁")

    # ── Sección: Dimensiones
    dims = _section("Dimensiones: Original vs Limpio", [
        html.Table(html.Tbody([
            _info_row("Dataset original",  shape["original"]),
            _info_row("Dataset limpio",    shape["limpio"]),
            _info_row("Filas eliminadas",  fmt_number(shape["diff_filas"])),
            _info_row("Columnas quitadas", str(shape["diff_cols"])),
        ]), style={"width": "100%", "borderCollapse": "collapse"}),
    ], icon="📐")

    # ── Sección: Validaciones
    val_rows = [
        _info_row("Registros duplicados",      f"{fmt_number(dupes['total'])} ({dupes['porcentaje']}%)"),
        _info_row("Columnas completamente vacías", str(len(empty_c)) + (f": {empty_c}" if empty_c else "")),
        _info_row("Columnas sin nombre (Unnamed)", str(col_names["sin_nombre"])),
        _info_row("Latitudes inválidas (fuera 24–50)",   fmt_number(coords["lat_invalidas"])),
        _info_row("Longitudes inválidas (fuera -130–-60)", fmt_number(coords["lon_invalidas"])),
        _info_row("Registros sin coordenadas",  fmt_number(coords["sin_coordenadas"])),
        _info_row("Horas fuera de [0–23]",      fmt_number(hours["invalidas"])),
        _info_row("Horas nulas",                fmt_number(hours["nulas"])),
        _info_row("Meses fuera de [1–12]",      fmt_number(months["invalidas"])),
    ]
    validaciones = _section("Validaciones de Integridad", [
        html.Table(html.Tbody(val_rows), style={"width": "100%", "borderCollapse": "collapse"}),
    ], icon="✅")

    # ── Sección: Nulos en dataset limpio
    if len(nulls_c) > 0:
        nulls_section = _section(
            f"Valores Nulos en Dataset Limpio ({len(nulls_c)} columnas afectadas)",
            _small_table(nulls_c, ["Columna", "Nulos", "% Nulos"]),
            icon="🕳️",
        )
    else:
        nulls_section = _section("Valores Nulos", [
            html.P("✅ Sin valores nulos en el dataset limpio.", style={"color": "#3fb950", "fontSize": "13px"}),
        ], icon="🕳️")

    # ── Sección: Valores negativos
    if len(negatives) > 0:
        neg_section = _section(
            "Valores Negativos Detectados",
            _small_table(negatives, ["Columna", "Valores negativos"]),
            icon="⚠️",
        )
    else:
        neg_section = _section("Valores Negativos", [
            html.P("✅ Sin valores negativos.", style={"color": "#3fb950", "fontSize": "13px"}),
        ], icon="⚠️")

    # ── Sección: Tipos de datos
    dtype_section = _section(
        "Tipos de Datos por Columna",
        _small_table(dtypes, ["Columna", "Tipo", "No Nulos", "Únicos"]),
        icon="🔢",
    )

    # ── Sección: Log de limpieza
    log_rows = []
    for i, entry in enumerate(clog):
        kind = entry.get("tipo", "info")
        icon_map = {"ok": "✅", "warning": "⚠️", "fix": "🔧", "info": "ℹ️", "error": "❌"}
        icon_e = icon_map.get(kind, "ℹ️")
        row_bg = "#f7fafc" if i % 2 == 0 else "#ffffff"
        log_rows.append(html.Tr([
            html.Td(f"{icon_e} {entry['paso']}",
                    style={"color": "#1a202c", "padding": "7px 12px", "fontSize": "12px",
                           "whiteSpace": "nowrap", "background": row_bg}),
            html.Td(entry["descripcion"],
                    style={"color": "#4a5568", "padding": "7px 12px", "fontSize": "12px",
                           "background": row_bg}),
            html.Td(_badge(str(entry["afectados"]), kind),
                    style={"padding": "7px 12px", "textAlign": "right", "background": row_bg}),
        ]))

    log_section = _section("Log de Transformaciones Aplicadas", [
        html.Table(
            [html.Thead(html.Tr([
                html.Th("Paso",        style={"color": "#718096", "fontSize": "10.5px",
                                              "padding": "8px 12px", "background": "#f7fafc",
                                              "textTransform": "uppercase", "letterSpacing": "0.05em"}),
                html.Th("Descripción", style={"color": "#718096", "fontSize": "10.5px",
                                              "padding": "8px 12px", "background": "#f7fafc",
                                              "textTransform": "uppercase", "letterSpacing": "0.05em"}),
                html.Th("Afectados",   style={"color": "#718096", "fontSize": "10.5px",
                                              "padding": "8px 12px", "background": "#f7fafc",
                                              "textAlign": "right", "textTransform": "uppercase",
                                              "letterSpacing": "0.05em"}),
            ])),
            html.Tbody(log_rows)],
            style={"width": "100%", "borderCollapse": "collapse",
                   "border": "1px solid #e2e8f0"},
        ),
    ], icon="🔧")

    return [
        kpi_row,
        dbc.Row([
            dbc.Col([carga, dims], xs=12, lg=5),
            dbc.Col([validaciones, neg_section], xs=12, lg=7),
        ], className="g-3 mb-3"),
        dbc.Row([
            dbc.Col(nulls_section, xs=12, lg=6),
            dbc.Col(dtype_section, xs=12, lg=6),
        ], className="g-3 mb-3"),
        log_section,
    ]


def _kpi_badge(label: str, value: str, kind: str = "info") -> html.Div:
    s = _BADGE.get(kind, _BADGE["info"])
    return html.Div(style={
        "background": s["background"],
        "border": f"1px solid {s['border']}",
        "borderRadius": "10px", "padding": "14px 18px", "textAlign": "center",
        "boxShadow": "0 1px 3px rgba(0,0,0,0.05)",
    }, children=[
        html.Div(value, style={"fontSize": "24px", "fontWeight": "800", "color": s["color"],
                                "letterSpacing": "-0.02em"}),
        html.Div(label, style={"fontSize": "11px", "color": "#718096", "marginTop": "4px",
                                "textTransform": "uppercase", "letterSpacing": "0.04em"}),
    ])


# ── Render de tabla ───────────────────────────────────────────────────────────

def _render_table(df) -> list:
    available = [c for c in _COLS_DISPLAY if c in df.columns]
    return [
        html.Div(className="filter-strip", children=[
            html.Div(className="filter-strip-title", children=["🔍 ", "Filtros"]),
            dbc.Row([
                dbc.Col([
                    html.Div("Estado", className="filter-label"),
                    dcc.Dropdown(
                        id="ds-filter-estado",
                        options=[{"label": e, "value": e}
                                 for e in sorted(df["Nombre de Estado"].dropna().unique())],
                        placeholder="Todos", clearable=True,
                    ),
                ], xs=12, md=4),
                dbc.Col([
                    html.Div("Mes", className="filter-label"),
                    dcc.Dropdown(
                        id="ds-filter-mes",
                        options=[{"label": m, "value": m}
                                 for m in df["Nombre Mes"].dropna().unique()],
                        placeholder="Todos", clearable=True,
                    ),
                ], xs=12, md=4),
                dbc.Col([
                    html.Div("Clima", className="filter-label"),
                    dcc.Dropdown(
                        id="ds-filter-clima",
                        options=[{"label": c, "value": c}
                                 for c in sorted(df["Clima"].dropna().unique())],
                        placeholder="Todos", clearable=True,
                    ),
                ], xs=12, md=4),
            ], className="g-2"),
        ]),
        html.Div(id="ds-count", style={"fontSize": "12px", "color": "#718096", "marginBottom": "8px"},
                 children=f"Mostrando {fmt_number(len(df))} registros"),
        dash_table.DataTable(
            id="ds-table",
            columns=[{"name": c, "id": c} for c in available],
            data=df[available].head(200).to_dict("records"),
            page_size=20, page_action="native",
            sort_action="native", filter_action="native",
            style_table={"overflowX": "auto", "borderRadius": "8px",
                         "border": "1px solid #e2e8f0"},
            style_header={
                "backgroundColor": "#f7fafc", "color": "#718096",
                "fontWeight": "700", "fontSize": "11px",
                "border": "1px solid #e2e8f0", "textTransform": "uppercase",
                "padding": "10px 12px",
            },
            style_cell={
                "backgroundColor": "#ffffff", "color": "#1a202c",
                "border": "1px solid #edf2f7", "fontSize": "13px",
                "padding": "8px 12px", "maxWidth": "200px",
                "overflow": "hidden", "textOverflow": "ellipsis",
            },
            style_data_conditional=[
                {"if": {"row_index": "odd"}, "backgroundColor": "#f7fafc"},
            ],
        ),
    ]


# ── Callbacks ─────────────────────────────────────────────────────────────────

@callback(
    Output("ds-tab-content", "children"),
    Input("ds-tabs", "active_tab"),
)
def switch_tab(tab):
    df = load_data()
    if tab == "tab-tabla":
        return _render_table(df)
    report = full_quality_report()
    return _render_quality(report, df)


@callback(
    Output("ds-table", "data"),
    Output("ds-count", "children"),
    Input("ds-filter-estado", "value"),
    Input("ds-filter-mes", "value"),
    Input("ds-filter-clima", "value"),
)
def update_table(estado, mes, clima):
    df = load_data()
    available = [c for c in _COLS_DISPLAY if c in df.columns]
    filtered = df.copy()
    if estado:
        filtered = filtered[filtered["Nombre de Estado"] == estado]
    if mes:
        filtered = filtered[filtered["Nombre Mes"] == mes]
    if clima:
        filtered = filtered[filtered["Clima"] == clima]
    count_msg = f"Mostrando {fmt_number(len(filtered))} registros (máx. 500 en tabla)"
    return filtered[available].head(500).to_dict("records"), count_msg
