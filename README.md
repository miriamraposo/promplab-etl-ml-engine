# 🧠 PrompLab Engine | Intelligent Data Cleaning & Analysis Core

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/pandas-%23150458.svg?style=for-the-badge&logo=pandas&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-%23EE4C2C.svg?style=for-the-badge&logo=PyTorch&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/scikit--learn-%23F7931E.svg?style=for-the-badge&logo=scikit-learn&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![Architecture](https://img.shields.io/badge/Architecture-Event%20Driven-orange?style=for-the-badge)

> **Nota Técnica:** Este repositorio es un *Showcase* de la arquitectura Full Stack de algunos  de los  modulos de **PrompLab**, una plataforma comercial integral de IA actualmente en despliegue.
>
> **Objetivo:** Demostrar capacidades de Ingeniería de Software, Data Science avanzado (Supervisado/No Supervisado) y desarrollo Frontend orientado a producto.

---

## 💡 Nota sobre Desarrollo

En PromptLab, la codificación repetitiva y de soporte se acelera usando **asistencia de IA**, mientras yo me enfoco en **arquitectura, diseño de flujo de datos, UX/UI, integración de modelos y decisiones estratégicas de ingeniería de software**. Esto permite entregar productos robustos, escalables y centrados en el usuario sin perder rigor técnico.

---

## 📋 Resumen del Proyecto

Este módulo constituye el motor de la plataforma. Su objetivo es democratizar la Ciencia de Datos permitiendo pasar de **datos crudos (Raw Data)** a **Insights predictivos** manteniendo el rigor técnico.

El sistema implementa una arquitectura **híbrida**: combina la velocidad de la automatización masiva (Heurística) con la inteligencia contextual (GenAI) y controles manuales ("Human-in-the-Loop").

### 📺 Demo en Video (1 min)
[![Ver Demo en LinkedIn](www.linkedin.com/in/miriam-raposo-promplab)]
*(Muy Pronto Clic en el icono para probar el flujo de Limpieza y ML)*

---

## 🚀 Características Técnicas Destacadas

### 1. Motor de Limpieza Secuencial (Pipeline Engine)
- **Orquestación:** `execute_pipeline_sequentially` garantiza la trazabilidad y orden de ejecución.
- **Robustez:** Wrappers de validación de tipos y errores antes de modificar el DataFrame.

### 2. Inferencia Semántica (Smart Type Detection)
- Más allá del `dtype`, detecta la **intención semántica** de la columna.
- Diferencia IDs, métricas y dimensiones por cardinalidad.
- Detecta automáticamente outliers y valores nulos.

### 3. Asistente Híbrido (Heurística + LLM)
- **Reglas estadísticas rápidas** (ej: "Si >60% nulos → Sugerir eliminar").
- **Capa Cognitiva:** Inyecta el perfil estadístico en **Google Gemini Pro** para sugerencias contextuales.

### 4. Text-to-SQL Generativo (RAG Tabular)
- "Chatear" con datasets estructurados.
- **Prompt Defense:** Restricción estricta a `SELECT`.
- Soporte multi-idioma (preguntas en español sobre DB en inglés).

### 5. AutoML & Predictive Engine 📈
- Pipelines con `ColumnTransformer`, imputación y escalado dinámico.
- Modelos: XGBoost, LightGBM, Random Forest.
- Auto-balanceo con SMOTE para clases desbalanceadas.
- La evaluación de modelos de clasificación no se basa únicamente en accuracy.  
  Se reportan métricas completas como precision, recall, F1 (macro y weighted) y matriz de confusión para evitar conclusiones engañosas en escenarios desbalanceados.

### 6. Advanced Analytics & Vision 🕸️👁️
- **Clustering No Supervisado:** K-Means, DBSCAN, optimización hiperparámetros.
- **Computer Vision:** ResNet34 (PyTorch) para embeddings y clustering visual.
- **Teoría de Grafos:** PageRank, Centralidad con NetworkX.
- **Series Temporales:** ARIMA y Holt-Winters con intervalos de confianza.

---

## 📂 Estructura del Código (Showcase)

### 🔧 `Backend/core/`
- `pipeline_engine.py`: Orquestador de transformaciones ETL.
- `visualization_engine.py`: Generador de especificaciones gráficas (Plotly JSON).

### 🧠 `Backend/intelligence/`
- `analyzer.py`: Inferencia estadística y semántica.
- `genai_agent.py`: Agente de SQL y sugerencias con LLMs.
- `model_manager.py`: Gestión de modelos y APIs (Singleton).

### 🔮 `Backend/ml/`
- `predictive_engine.py`: Entrenamiento supervisado y evaluación.
- `clustering_service.py`: Segmentación tabular.
- `vision_clustering.py`: Agrupación de imágenes con Deep Learning.
- `network_analysis.py`: Análisis de grafos topológico.

### 🎨 `Frontend/` (React)
- `DataPrepPage.jsx`: Flujo "Human-in-the-Loop".
- `ModelTrainerUI.jsx`: Interfaz AutoML No-Code.
- `ClusteringWorkbench.jsx`: Laboratorio de segmentación.
- `AnalysisTools.jsx`: Simulación, grafos y series temporales.
- `EducationalModals.jsx`: Explicabilidad de la IA (XAI).

---
## 🚀 Endpoint de ejemplo: Entrenamiento de Visión

Este endpoint demuestra cómo se gestiona un **flujo completo de entrenamiento de modelos de visión** en PromptLab, integrando decisiones de backend, ML y UX.

```python
# Lock global para prevenir entrenamientos concurrentes
if not TRAINING_LOCK.acquire(blocking=False):
    return {"success": False, "error": "Ya hay un entrenamiento en curso."}, 429

# Selección de imágenes: cluster específico o etiquetas generales
image_records = get_images_for_training(user_id=current_user.id, project_id=project_id, cluster_id=cluster_id)

# Entrenamiento del modelo (ResNet34 por defecto) con parámetros de usuario
training_result = vision_prediction_service.train_model(
    image_records=image_records,
    model_arch=model_arch,
    epochs=epochs,
    learning_rate=learning_rate,
    device=device
)

# Guardado temporal del modelo para pruebas y retorno de métricas
temp_id = save_temp_model(training_result["model"])
```

### ⚖️ Tradeoffs de Rendimiento

| Decisión técnica | Propósito | Beneficio |
| :--- | :--- | :--- |
| **Lock global** | Evita entrenamientos concurrentes | Protección de recursos y consistencia de resultados |
| **Batch de imágenes limitado** | Prevención de saturación de RAM | Datasets grandes sin explotar GPU/CPU |
| **Device autodetect** | Flexibilidad en hardware | Compatible con CPU y GPU automáticamente |
| **Guardado temporal de modelo** | No saturar disco | Permite pruebas rápidas sin persistencia inmediata |


## 🛠 Stack Tecnológico

- **Frontend:** React, Vite, Material UI, Recharts, React Force Graph.
- **Backend:** Python 3.11.9, Flask.
- **Data Science:** Pandas, NumPy, Scikit-learn, NetworkX, Statsmodels.
- **Deep Learning:** PyTorch, Torchvision (ResNet).
- **GenAI:** Google Gemini Pro SDK.

---

