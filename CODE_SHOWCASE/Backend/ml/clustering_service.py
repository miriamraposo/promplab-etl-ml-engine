# services/tabular_clustering.py

import logging
import numpy as np
import pandas as pd
from typing import List, Dict, Any
from kneed import KneeLocator
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.cluster import KMeans, DBSCAN
from sklearn.decomposition import PCA
from sklearn.neighbors import NearestNeighbors
from sklearn.metrics import silhouette_score

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class TabularClusteringService:
    """
    Servicio de Machine Learning No Supervisado para datos tabulares.

    Características:
    - Preprocesamiento automático (detección de tipos y escalado).
    - Protección contra alta cardinalidad en categóricas.
    - Detección automática de hiperparámetros (K óptimo, epsilon DBSCAN).
    """

    def _get_preprocessing_pipeline(self, df: pd.DataFrame) -> Pipeline:
        """
        Construye un pipeline de transformación robusto para clustering.

        Estrategia:
        - Numéricas: imputación por mediana + estandarización.
        - Categóricas: imputación por moda + OneHotEncoding.
        - Filtrado de columnas categóricas con >20 valores únicos.

        Args:
            df (pd.DataFrame): Datos tabulares sin target.

        Returns:
            Pipeline: Pipeline de preprocesamiento listo para clustering.
        """
        try:
            numeric_features = df.select_dtypes(include=np.number).columns.tolist()
            all_categorical = df.select_dtypes(include=['object', 'category']).columns.tolist()
            
            MAX_UNIQUE_CATEGORIES = 20
            safe_categorical = [
                col for col in all_categorical 
                if 1 < df[col].nunique() <= MAX_UNIQUE_CATEGORIES
            ]
            
            transformers = []
            if numeric_features:
                transformers.append((
                    'num', 
                    Pipeline([
                        ('imputer', SimpleImputer(strategy='median')),
                        ('scaler', StandardScaler())
                    ]), 
                    numeric_features
                ))

            if safe_categorical:
                transformers.append((
                    'cat', 
                    Pipeline([
                        ('imputer', SimpleImputer(strategy='most_frequent')),
                        ('onehot', OneHotEncoder(handle_unknown='ignore', sparse_output=False))
                    ]), 
                    safe_categorical
                ))

            if not transformers:
                raise ValueError("No hay columnas válidas para clustering (solo IDs o texto libre).")

            return Pipeline([('preprocessor', ColumnTransformer(transformers, remainder='drop'))])

        except Exception as e:
            logger.error(f"Error construyendo pipeline: {e}")
            raise

    def run_kmeans_clustering(self, tabular_data: List[Dict], n_clusters: int = 5) -> Dict[str, Any]:
        """
        Ejecuta K-Means End-to-End: preprocesamiento -> modelado -> evaluación -> visualización.

        Args:
            tabular_data (List[Dict]): Datos tabulares como lista de diccionarios.
            n_clusters (int): Número de clusters deseado.

        Returns:
            dict: {
                'success': bool,
                'labels': List[int],
                'metrics': Dict[str, float],
                'plot_coords': List[List[float]],
                'summary': Dict[int, Dict[str, float]]
            }
        """
        try:
            df = pd.DataFrame(tabular_data)
            pipeline = self._get_preprocessing_pipeline(df)
            features = pipeline.fit_transform(df)

            # Modelado K-Means
            kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init="auto").fit(features)
            labels = kmeans.labels_

            # PCA 2D para gráficos
            pca_coords = PCA(n_components=2, random_state=42).fit_transform(features)

            # Métricas
            metrics = {
                "inertia": float(kmeans.inertia_),
                "silhouette": float(silhouette_score(features, labels)) if n_clusters > 1 else 0
            }

            return {
                "success": True,
                "labels": labels.tolist(),
                "metrics": metrics,
                "plot_coords": pca_coords.tolist(),
                "summary": self._generate_cluster_summary(df, labels)
            }

        except Exception as e:
            logger.error(f"Error en run_kmeans_clustering: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    def suggest_dbscan_params(self, tabular_data: List[Dict]) -> Dict[str, Any]:
        """
        AutoML: sugiere parámetros óptimos para DBSCAN usando la heurística del codo.

        Args:
            tabular_data (List[Dict]): Datos tabulares.

        Returns:
            dict: {
                'success': bool,
                'suggested_eps': float,
                'suggested_min_samples': int
            }
        """
        try:
            df = pd.DataFrame(tabular_data)
            features = self._get_preprocessing_pipeline(df).fit_transform(df)
            
            min_samples = max(5, 2 * features.shape[1])
            neighbors = NearestNeighbors(n_neighbors=min_samples).fit(features)
            distances, _ = neighbors.kneighbors(features)
            k_distances = np.sort(distances[:, min_samples - 1])

            kneedle = KneeLocator(range(len(k_distances)), k_distances, curve="convex", direction="increasing")
            eps = kneedle.elbow_y or float(np.median(k_distances))

            return {
                "success": True,
                "suggested_eps": round(eps, 4),
                "suggested_min_samples": min_samples
            }

        except Exception as e:
            logger.error(f"Error en suggest_dbscan_params: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    def _generate_cluster_summary(self, df: pd.DataFrame, labels: np.ndarray) -> Dict[int, Dict[str, float]]:
        """
        Genera perfiles descriptivos (centroides interpretables) para cada clúster.

        Args:
            df (pd.DataFrame): Datos originales.
            labels (np.ndarray): Etiquetas de cluster.

        Returns:
            Dict[int, Dict[str, float]]: Media de cada feature numérica por cluster.
        """
        df_clustered = df.copy()
        df_clustered['Cluster'] = labels
        numeric_cols = df_clustered.select_dtypes(include=np.number).columns.drop('Cluster', errors='ignore')
        summary = df_clustered.groupby('Cluster')[numeric_cols].mean().to_dict(orient="index")
        return summary
