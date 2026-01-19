#Este archivo demuestra: Lógica de Negocio, Estadística, Inferencia de Tipos.*


import pandas as pd
import numpy as np

# Inferencia heurística orientada a EDA y pipelines automáticos.
# Prioriza decisiones seguras sobre clasificaciones agresivas.


def detect_semantic_type(
    series: pd.Series, 
    col_name: str,
    id_uniqueness_ratio: float = 0.95,
    categorical_max_values: int = 50 
) -> str:
    """
    Realiza una INFERENCIA SEMÁNTICA del tipo de dato, superando al dtype técnico de Pandas.

    Diseño híbrido:
    - Heurísticas determinísticas como baseline confiable y reproducible.
    - Preparada para integrarse con sistemas de IA que sugieren
      ajustes de umbrales o reinterpretaciones según contexto de dominio.

    Modelo de uso:
    - Puede operar de forma autónoma en pipelines automáticos.
    - Puede alimentar sistemas de recomendación basados en IA
       sin perder trazabilidad ni control humano.

    Este enfoque permite:
    - Automatización segura por defecto.
    - Asistencia inteligente no destructiva.
     """
    
    # Heurísticas determinísticas:
    # Estos criterios funcionan de forma autónoma y pueden ser
    # utilizados como baseline o como features explicables
    # para sistemas de recomendación basados en IA.

    non_null_series = series.dropna()
    if non_null_series.empty:
        return "categorical"

    # 1. Detección de Fechas (Prioridad Alta)
    if pd.api.types.is_datetime64_any_dtype(non_null_series):
        return "datetime"
    
    # 2. Análisis Numérico Profundo
    if pd.api.types.is_numeric_dtype(non_null_series):
        non_null_count = len(non_null_series)
        unique_vals_count = non_null_series.nunique()
        unique_ratio = unique_vals_count / non_null_count if non_null_count else 0


        
        # Heurística para IDENTIFICADORES (ID):
        # Si es entero Y casi todos los valores son únicos => Es un ID, no una métrica.
        is_likely_id = (
            pd.api.types.is_integer_dtype(non_null_series) and 
            unique_ratio >= id_uniqueness_ratio
        )
        
        # Validación semántica por nombre de columna
        is_named_as_id = any(keyword in col_name.lower() for keyword in ['id', 'código', 'uuid', 'sku'])

        if is_likely_id or (is_named_as_id and unique_ratio > 0.5):
            return "categorical" 

        # Heurística para Categorías Numéricas (Baja Cardinalidad):
        # Ej: Calificación de 1 a 5. No es continuo, es ordinal/categórico.
        if 1 < unique_vals_count <= categorical_max_values:
            # Verificamos que no sean decimales reales
            if pd.api.types.is_float_dtype(non_null_series) and not (non_null_series % 1 != 0).any():
                 return "categorical"

        return "numeric" # Es una métrica real continua

    return "categorical"