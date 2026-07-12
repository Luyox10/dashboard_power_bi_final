# Dashboard de Accidentes de Tránsito — EE.UU. 2022

Aplicación web multipágina, interactiva y de estilo ejecutivo para el análisis de los accidentes de tránsito fatales ocurridos en Estados Unidos durante el año 2022. Desarrollada como proyecto académico final usando datos reales del sistema **NHTSA FARS**.

---

## Descripción

El dashboard permite explorar **39,221 accidentes fatales** a través de filtros globales, gráficos interactivos y un mapa geoespacial. El análisis cubre patrones temporales (mes, hora, día), geográficos (estado, ciudad), climáticos (clima, luz), causales (causas, tipo de accidente) y de entorno (zona de trabajo, rural/urbano).

---

## Estructura del proyecto

```
proyecto_final_dashboard/
├── app.py                        # Punto de entrada, routing, servidor Dash
├── requirements.txt              # Dependencias Python con versiones exactas
├── README.md
├── assets/
│   └── styles.css                # Tema ejecutivo claro (CSS variables)
├── components/
│   ├── layout.py                 # Estructura raíz: sidebar + contenido
│   ├── sidebar.py                # Barra lateral oscura con navegación
│   ├── navbar.py                 # Topbar con breadcrumb y contador de registros
│   ├── cards.py                  # Componentes KPI card y chart card
│   └── charts.py                 # Helpers Plotly: apply_layout, empty_figure, choropleth
├── pages/
│   ├── dashboard.py              # Resumen: KPIs + 7 gráficos + mapa + filtros globales
│   ├── estados.py                # Ranking, choropleth, top-15 barh, scatter comparativo
│   ├── clima.py                  # Barh clima, donut luz, barh fallecidos
│   ├── causas.py                 # Causas, tipos, día semana, zona trabajo, rural/urbano
│   ├── mapa.py                   # Mapa OpenStreetMap grande con filtros y tooltips
│   ├── dataset.py                # Reporte de calidad + vista previa interactiva
│   └── acerca.py                 # Objetivo, ETL, tecnologías, conclusiones
├── services/
│   ├── data_loader.py            # Carga, caché, auto-detección encoding/delimitador
│   └── data_quality.py           # Reporte completo de calidad del dataset
├── utils/
│   ├── data_cleaning.py          # Pipeline ETL: renombrado, duplicados, coords, horas…
│   ├── aggregations.py           # Funciones de agregación reutilizables
│   └── formatting.py             # fmt_number, get_state_abbrev, short_label…
├── tests/
│   └── test_data.py              # Tests de integridad del pipeline ETL
└── dataset/
    └── Accidentes 2022 - Traducido Español.xlsx - Accidentes USA 2022.csv
```

---

## Instalación

**Requisitos:** Python 3.13 (recomendado) o 3.10+

```bash
# 1. Clonar o descomprimir el proyecto
cd proyecto_final_dashboard

# 2. Crear entorno virtual (opcional pero recomendado)
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux / macOS

# 3. Instalar dependencias
pip install -r requirements.txt
```

---

## Ejecución

```bash
python app.py
```

La aplicación estará disponible en: **http://127.0.0.1:8050**

> El CSV original en `dataset/` **no se modifica**. La limpieza opera en memoria con caché.

---

## Dataset

| Campo | Valor |
|---|---|
| **Archivo** | `Accidentes 2022 - Traducido Español.xlsx - Accidentes USA 2022.csv` |
| **Ruta** | `dataset/` |
| **Fuente** | NHTSA FARS — Fatality Analysis Reporting System |
| **Año** | 2022 |
| **País** | Estados Unidos de América |
| **Filas originales** | 39,221 |
| **Columnas** | 45 variables en español |
| **Encoding** | UTF-8 (auto-detectado) |
| **Delimitador** | Coma `,` |

### Columnas clave

`Numero de Caso` · `Nombre de Estado` · `Nombre Ciudad` · `Decesos` · `Clima` · `Luz` ·
`Causa del Accidente` · `Tipo de Accidente` · `Nombre Mes` · `Hora` · `Latitud` · `Longitud` ·
`Peatones` · `Vehiculos automotores` · `Rural o Urbano` · `Zona de Trabajo` · `Tipo Interseccion`

---

## Funcionalidades

- **Filtros globales** en Dashboard y Mapa: Estado, Mes, Clima, Tipo de accidente.
- **Loading spinners** en todos los gráficos durante la carga de datos.
- **Tooltips detallados** con hover en todos los gráficos y el mapa.
- **Mensajes de sin datos** cuando los filtros devuelven cero resultados.
- **Mapa OpenStreetMap** sin token API requerido.
- **Reporte de calidad** automático: nulos, duplicados, tipos, coordenadas inválidas, log ETL.
- **Vista previa interactiva** del dataset con filtros y paginación.
- **Caché en memoria**: el CSV se lee una sola vez por sesión.

---

## Páginas

### 1. Dashboard (`/`)
KPIs dinámicos (accidentes, fallecidos, estados, ciudades) · Top-10 estados (barh) ·
Accidentes por mes (línea dual-eje) · Por hora 0–23 con hora pico · Por clima (donut) ·
Top-10 causas (barh) · Tipo de accidente (barh) · Mapa OpenStreetMap mini.
Filtros globales que actualizan todos los componentes.

### 2. Estados (`/estados`)
Ranking top-3 (KPI cards con medalla) · Mapa choropleth USA · Top-15 accidentes (barh) ·
Top-15 fallecidos (barh) · Scatter comparativo accidentes vs fallecidos con tasa de mortalidad.

### 3. Clima (`/clima`)
Accidentes por condición climática (barh) · Distribución de condición de luz (donut) ·
Fallecidos por clima (barh) · Fallecidos por luz (barh).

### 4. Causas (`/causas`)
Top-15 causas (barh) · Top-10 tipos de accidente (barh) · Por día de semana (fines de semana en rojo) ·
Zona de trabajo (barh) · Rural vs Urbano (donut).

### 5. Mapa (`/mapa`)
Mapa grande OpenStreetMap · Filtros: Estado, Mes, Clima, Tipo · Slider de puntos (500–15,000) ·
Tooltips: Estado, Ciudad, Clima, Tipo, Fallecidos · Contador dinámico de puntos.

### 6. Dataset (`/datos`)
**Pestaña Reporte de Calidad:** filas, columnas, duplicados, nulos, tipos de datos,
coordenadas inválidas, horas/meses fuera de rango, log de transformaciones ETL.
**Pestaña Vista Previa:** tabla interactiva con filtros Estado/Mes/Clima, sort nativo y paginación.

### 7. Acerca (`/acerca`)
Objetivo del proyecto · Dataset (nombre real, filas, columnas, encoding) ·
Proceso ETL (5 pasos documentados) · Tecnologías (pills con color por tech) ·
Tabla de tecnologías con descripción · Conclusiones del análisis · Columnas del dataset.

---

## Capturas recomendadas

Para documentar el proyecto, se recomienda capturar:

1. **Dashboard** con filtros aplicados (p. ej. Texas, Junio) mostrando KPIs actualizados.
2. **Mapa** con zoom sobre California/Texas mostrando tooltips.
3. **Estados** — scatter comparativo con etiquetas de estado.
4. **Causas** — fila completa con zona de trabajo y donut rural/urbano.
5. **Dataset** — pestaña Reporte de Calidad mostrando el log ETL.
6. **Acerca** — sección de tecnologías y conclusiones.

---

## Tecnologías

| Tecnología | Versión | Uso |
|---|---|---|
| Python | 3.13 | Lenguaje principal |
| Dash | 4.4.0 | Framework web reactivo multipágina |
| Plotly | 6.9.0 | Visualizaciones interactivas |
| Pandas | 2.3.3 | ETL y agregaciones |
| NumPy | 2.2.6 | Operaciones vectorizadas |
| Dash Bootstrap Components | 2.0.4 | Grid responsivo y UI |
| Google Colab | — | EDA exploratorio previo |
| Power BI | — | Prototipo de métricas y diseño |
| OpenStreetMap | — | Mapa base (sin token API) |

---

## Posibles mejoras

- **Exportación a PDF/CSV** desde la vista previa del dataset.
- **Comparador de estados** lado a lado con selección múltiple.
- **Series temporales horarias** desglosadas por día de semana.
- **Integración con datos de años anteriores** (2020–2021) para tendencias.
- **Despliegue en Render / Railway** usando el `gunicorn` incluido en requirements.
- **Geocluster** en el mapa para mejorar rendimiento con >15,000 puntos.
- **Tests de regresión** para los callbacks principales con `pytest-dash`.
