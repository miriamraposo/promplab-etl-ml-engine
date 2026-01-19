#Este archivo demuestra: Integración LLM, Prompt Engineering, Seguridad.

# Seguridad por diseño:
# - El LLM no accede a datos reales ni credenciales.
# - Opera únicamente sobre metadatos (schema + summary).
# - La ejecución del SQL ocurre en una capa separada.


import logging
import json
from typing import Any

logger = logging.getLogger(__name__)

def generate_sql_from_question(
    user_query: str, 
    table_name: str, 
    columns_schema: dict, 
    db_table_summary: str,
    model_manager: Any
) -> str:
    """
    Genera consultas SQL a partir de lenguaje natural utilizando RAG
    (Retrieval-Augmented Generation).

    Modelo de Seguridad:
    - El LLM opera exclusivamente sobre metadatos curados (schema + summary).
    - Los datos reales y credenciales permanecen aislados en la infraestructura (Supabase).
    - Este módulo NO ejecuta consultas SQL, solo las genera.

   Características de Seguridad (Prompt Defense):
   1. Schema Injection para evitar alucinaciones de columnas.
   2. Read-Only Enforcement (solo SELECT).
   3. Traducción semántica cross-language (ES → EN).
"""

    
    # Formateo del esquema para el contexto del LLM
    schema_str = "\n".join([f'- "{col}" ({dtype})' for col, dtype in columns_schema.items()])

    # Manejo de nombres de tablas con esquemas (public.users -> "public"."users")
    if "." in table_name:
        schema_part, table_part = table_name.split(".", 1)
        formatted_table_name = f'"{schema_part}"."{table_part}"'
    else:
        formatted_table_name = f'"{table_name}"'

    # --- PROMPT SYSTEM ---
    prompt = f"""
    Eres un analista de datos experto en PostgreSQL.
    Tu tarea es traducir la pregunta del usuario a una consulta SQL válida.

    🚨 REGLAS ESTRICTAS DE SEGURIDAD:
    1. Responde SÓLO con el código SQL. Sin markdown, sin explicaciones.
    2. Genera SÓLO consultas de tipo `SELECT`. (Prohibido DELETE, UPDATE, DROP).
    3. Para comparar textos, usa SIEMPRE `ILIKE` (Case Insensitive).
    4. DETECCIÓN DE IDIOMA: Si el usuario busca en español (ej: 'motocicletas') y los datos 
       están en inglés (ej: 'motorcycles'), TRADUCE el valor en el filtro WHERE.

    CONTEXTO TÉCNICO:
    - Tabla: {formatted_table_name} 
    - Esquema: \n{schema_str}
    - Resumen de Datos: \n{db_table_summary}

    Pregunta: "{user_query}"
    SQL:
    """
    
    try:
        # tool_response = model_manager.get_tool("API: Google Gemini Pro")
        # model = tool_response["tool_object"]
        # response = model.generate_content(prompt)
        
        # Simulación de respuesta para el showcase
        sql_query = "SELECT * FROM users LIMIT 10" # Placeholder
        
        # --- Self-Correction / Validación ---
        # Verificamos que el modelo no haya generado código malicioso
        if not sql_query.strip().upper().startswith("SELECT"):
            raise ValueError("Security Alert: Generated query is not SELECT.")
            
        return sql_query

    except Exception as e:
        logger.error(f"Error generando SQL con IA: {e}")
        raise ValueError(mejorar_mensaje_error(e, "Google Gemini"))

def mejorar_mensaje_error(e: Exception, provider: str) -> str:
    """
    UX: Traduce errores técnicos de APIs (403, Quota Exceeded) a mensajes 
    amigables para el usuario final en español.
    """
    error_str = str(e)

    if "API_KEY_INVALID" in error_str:
        return "⚠️ La clave API configurada no es válida. Por favor revísala."
    
    if "quota_exceeded" in error_str:
        return f"⚠️ Se ha excedido la cuota gratuita del proveedor {provider}."

    return f"Error de conexión con {provider}: {error_str}"