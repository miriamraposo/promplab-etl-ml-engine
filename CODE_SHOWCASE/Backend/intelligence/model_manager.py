
# ⚠️ Nota de mantenimiento:
# El SDK `google.generativeai` ha sido deprecado.
# Este showcase utiliza la API anterior por simplicidad,
# pero el ModelManager está diseñado para permitir
# la migración transparente a `google.genai` sin cambios
# en la capa de negocio.


#######################
#Codigo Actual
#######################


import logging
import threading
import os
from typing import Optional, Dict, Any

# --- IMPORTS CONDICIONALES (Optimización) ---
# Permite que la aplicación arranque rápido aunque falten dependencias pesadas
# o se esté ejecutando en un entorno con recursos limitados (Cloud Run).

try:
    import google.generativeai as genai
except ImportError:
    genai = None

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

# Omitimos imports de Visión/ML para este showcase
# from services.clustering import ClusteringService 
# from ultralytics import YOLO

logger = logging.getLogger(__name__)

class ModelManager:
    """
    Gestor Central de Modelos de IA (Model Gateway).
    
    Patrones de Diseño:
    1. Singleton: Garantiza una única instancia de configuración global.
    2. Lazy Loading: Los modelos pesados (Visión/ML) solo se cargan en RAM bajo demanda.
    3. Abstract Factory: Provee una interfaz unificada para obtener modelos (API o Locales).
    """
    _instance = None
    _lock = threading.Lock()

    def __new__(cls, *args, **kwargs):
        # Implementación Thread-Safe del patrón Singleton
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super(ModelManager, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        if hasattr(self, '_initialized') and self._initialized:
            return
        
        self._lock = threading.Lock()
        logger.info("⚙️ Inicializando ModelManager (Modo Cloud Native - Lazy Loading)...")
        
        # Cache de clientes API para reutilizar conexiones (Connection Pooling)
        self._api_clients_cache = {}
        
        # Variables para modelos pesados (se inicializan en None para ahorrar RAM al inicio)
        self._image_classifier = None
        self._object_detector = None
        self._clustering_service = None 
        
        # Catálogo de Herramientas Disponibles (Strategy Pattern)
        self.AVAILABLE_TOOLS = {
            # --- APIS (Ligeras y Escalables) ---
            "API: Google Gemini Pro": "models/gemini-1.5-flash", 
            "API: OpenAI GPT-4o": "gpt-4o", 
            
            # --- Modelos Locales (Carga Perezosa) ---
            "Local: Image Classifier (ViT)": "google/vit-base-patch16-224",
            "Local: Image Clustering (K-Means)": "clustering_kmeans"
        }
        
        self._initialized = True

    def setup_api_keys(self, google_api_key: Optional[str] = None, openai_api_key: Optional[str] = None):
        """
        Configura los clientes de API de manera segura.
        Permite inyectar claves desde variables de entorno o configuración de usuario.
        """
        if google_api_key and genai:
            try:
                # Nota: en la versión migrada a `google.genai`
                # se cacheará un cliente por instancia y no el módulo

                genai.configure(api_key=google_api_key)
                self._api_clients_cache['google'] = genai 
                logger.info("✅ Cliente Google Gemini configurado.")
            except Exception as e:
                logger.error(f"❌ Error config Google API: {e}")
        
        if openai_api_key and OpenAI:
            try:
                client = OpenAI(api_key=openai_api_key)
                self._api_clients_cache['openai'] = client
                logger.info("✅ Cliente OpenAI configurado.")
            except Exception as e:
                logger.error(f"❌ Error config OpenAI API: {e}")

    # -------------------------------------------------------------------------
    # LAZY LOADERS (Optimización de Memoria RAM)
    # -------------------------------------------------------------------------
    # Estos métodos demuestran conocimiento de gestión de recursos en la nube.
    
    def _get_or_load_clustering_service(self):
        # Simulación de carga diferida
        if self._clustering_service is None:
            with self._lock:
                if self._clustering_service is None:
                    logger.info("🚀 Cargando ClusteringService en RAM (On-Demand)...")
                    # self._clustering_service = ClusteringService()
                    logger.info("✅ ClusteringService listo.")
        return self._clustering_service

    # -------------------------------------------------------------------------
    # GESTIÓN DE HERRAMIENTAS Y SEGURIDAD (BYOK)
    # -------------------------------------------------------------------------
    
    def get_tool(self, tool_display_name: str) -> Dict[str, Any]:
        """
        Devuelve el cliente del modelo solicitado, manejando la autenticación
        dinámica (Bring Your Own Key) si el usuario lo requiere.
        """
        tool_id = self.AVAILABLE_TOOLS.get(tool_display_name)
        if not tool_id:
            return {"success": False, "error": f"Herramienta no reconocida: {tool_display_name}"}

        provider = "google" if "Google" in tool_display_name else "openai" if "OpenAI" in tool_display_name else "local"

        # Lógica BYOK (Bring Your Own Key) simulada
        # Permite que usuarios Enterprise usen sus propias credenciales
        # user_key = obtener_clave_usuario_contexto()
        # if user_key: usar_clave_usuario()

        if provider != "local":
            client = self._api_clients_cache.get(provider)
            if not client:
                # Fallback a variables de entorno del sistema
                env_key = os.environ.get(f"{provider.upper()}_API_KEY")
                if env_key:
                    self.setup_api_keys(**{f"{provider}_api_key": env_key})
                    client = self._api_clients_cache.get(provider)
            
            if not client:
                 return {"success": False, "error": f"Cliente {provider} no configurado."}

            return {
                "success": True, 
                "tool_type": "api", 
                "tool_object": client, 
                "model_id": tool_id, 
                "provider": provider
            }

        # Manejo de modelos locales (Lazy Loading)
        elif "Clustering" in tool_display_name:
            service = self._get_or_load_clustering_service()
            return {"success": True, "tool_object": service, "tool_type": "local_ml"}
            
        return {"success": False, "error": "Herramienta no implementada en showcase."}