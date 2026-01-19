import logging
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, Any, Callable

logger = logging.getLogger(__name__)

"""
Motor de visualización orientado a análisis exploratorio automatizado.

Abstrae la complejidad de Plotly mediante:
- Selección automática de tipo de gráfico
- Agregaciones dinámicas según volumen temporal
- Estilos visuales consistentes
- Protección de rendimiento en datasets grandes
"""


DEFAULT_STYLE = {
    'width': 800, 'height': 600,
    'bgcolor': 'white', 'font_color': 'black', 'font_size': 14
}

def _aplicar_estilo(fig, **kwargs):
    """Middleware de estilo: Garantiza coherencia visual en toda la plataforma."""
    fig.update_layout(
        width=kwargs.get('width', DEFAULT_STYLE['width']),
        height=kwargs.get('height', DEFAULT_STYLE['height']),
        plot_bgcolor=kwargs.get('bgcolor', DEFAULT_STYLE['bgcolor']),
        font=dict(
        size=kwargs.get('font_size', DEFAULT_STYLE['font_size']),
        color=kwargs.get('font_color', DEFAULT_STYLE['font_color'])
)

        margin=dict(l=40, r=40, t=60, b=40)
    )
    return fig

# --- GENERADORES DE GRÁFICOS (Estrategias) ---

def grafico_series_tiempo(df: pd.DataFrame, **kwargs):
    """
    Visualización inteligente de series temporales.
    
    Características:
    - Agrupación dinámica (Time Bucketing) según el rango total (Hora/Día/Mes).
    - Selección automática del tipo de gráfico (Línea vs Barras) según densidad.
    - Enfoque no destructivo: los outliers se analizan visualmente
      mediante box plots en gráficos complementarios.
    """
    column_name = kwargs.get('x')
    title = kwargs.get('title', f"Tendencia temporal de {column_name}")

    df_copy = df.copy()
    df_copy["fecha"] = pd.to_datetime(df_copy[column_name], errors="coerce")
    df_copy.dropna(subset=["fecha"], inplace=True)

    # Lógica de Agrupación Dinámica
    total_days = (df_copy["fecha"].max() - df_copy["fecha"].min()).days
    if total_days <= 1:
        bucket_freq, freq_label = "H", "Hora"
    elif total_days <= 90:
        bucket_freq, freq_label = "D", "Día"
    else:
        bucket_freq, freq_label = "M", "Mes"

    grouped = df_copy.set_index("fecha").resample(bucket_freq).size().reset_index(name="conteo")

    # Decisión automática de visualización
    chart_type = "line" if len(grouped) > 20 else "bar"
    
    if chart_type == "bar":
        fig = px.bar(grouped, x="fecha", y="conteo", title=title)
    else:
        fig = px.line(grouped, x="fecha", y="conteo", title=title)
        fig.update_traces(mode="lines+markers")

    return _aplicar_estilo(fig, **kwargs)



def grafico_barras(df: pd.DataFrame, **kwargs):
    """Genera gráficos de barras manejando conteos automáticos si no se pasa eje Y."""
    x, y = kwargs.get('x'), kwargs.get('y')
    
    if y is None and x:
        # Auto-aggregation: Si no hay Y, contamos la frecuencia de X
        df_plot = df[x].value_counts().reset_index()
        df_plot.columns = [x, 'conteo']
        # Modo exploratorio: conteo automático si no se especifica eje Y
        y = 'conteo'
    else:
        df_plot = df

    fig = px.bar(df_plot, x=x, y=y, title=kwargs.get('title'), text=y)
    fig.update_traces(textposition='outside')
    return _aplicar_estilo(fig, **kwargs)



def grafico_matriz_correlacion(df: pd.DataFrame, **kwargs):
    """Heatmap de correlación para análisis multivariado."""
    df_numerico = df.select_dtypes(include='number')
    
    # Protección de rendimiento: Limitamos a las primeras 20 columnas
    # Límite heurístico para mantener legibilidad visual y performance

    if df_numerico.shape[1] > 20:
        df_numerico = df_numerico.iloc[:, :20]
        
    fig = px.imshow(
        df_numerico.corr(),
        text_auto=True,
        aspect="auto",
        color_continuous_scale='RdBu_r',
        title="Matriz de Correlación"
    )
    return _aplicar_estilo(fig, **kwargs)

# -----------------------------------------------------------------------------
# DISPATCHER DE VISUALIZACIÓN
# -----------------------------------------------------------------------------
PLOT_GENERATORS: Dict[str, Callable] = {
    "timeseries": grafico_series_tiempo,
    "bar": grafico_barras,
    "scatter": lambda df, **k: _aplicar_estilo(px.scatter(df, x=k['x'], y=k['y']), **k),
    "histogram": lambda df, **k: _aplicar_estilo(px.histogram(df, x=k['x']), **k),
    "correlation_matrix": grafico_matriz_correlacion,
    # ... otros tipos mapeados
}

def generate_plot(df: pd.DataFrame, plot_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
    
    """
    Factory Method para generación segura de gráficos.

    Retorna:
    - JSON serializable para frontends o dashboards
    - Errores controlados para consumo en pipelines automatizados
    """

    if plot_type not in PLOT_GENERATORS:
        return {"success": False, "error": f"Gráfico '{plot_type}' no soportado."}

    try:
        generator = PLOT_GENERATORS[plot_type]
        fig = generator(df, **params)
        return {"success": True, "plot_spec": fig.to_json()}
    except Exception as e:
        logger.error(f"Error generando gráfico: {e}")
        return {"success": False, "error": str(e)}