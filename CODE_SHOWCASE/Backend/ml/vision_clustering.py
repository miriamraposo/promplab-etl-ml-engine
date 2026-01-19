#Extracto de codigo de Clustering de Imagenes

import logging
import numpy as np
from typing import List, Dict, Any
from io import BytesIO
from PIL import Image

# Imports de Machine Learning y Deep Learning
import torch
import torch.nn as nn
from torchvision import models, transforms
from sklearn.cluster import KMeans, DBSCAN
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, davies_bouldin_score

logger = logging.getLogger(__name__)

class VisionClusteringService:
    """
    Servicio avanzado de Clustering de Imágenes utilizando Deep Learning.
    
    Arquitectura:
    1. Feature Extraction: Utiliza ResNet34 pre-entrenada en ImageNet para convertir imágenes en vectores densos (embeddings).
    2. Dimensionality Reduction: Aplica PCA para optimizar el espacio vectorial, reteniendo el 95% de la varianza para
       reducir ruido y evitar la maldición de la dimensionalidad.
    3. Clustering: Aplica algoritmos no supervisados (K-Means/DBSCAN) sobre los embeddings.
    
    Soporta CPU y GPU automáticamente, detectando hardware disponible.
    """
    
    def __init__(self):
        # Detección automática de aceleración por hardware (GPU/CPU)
        self.device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
        self.feature_extractor = self._load_feature_extractor()
        self.transform = self._get_transforms()
        logger.info(f"VisionClusteringService inicializado en dispositivo: {self.device}")

        

    def _load_feature_extractor(self) -> nn.Module:
        """
        Carga ResNet34 y elimina la capa de clasificación (Fully Connected)
        para utilizarla como extractor de características puro.
        """
        try:
            model = models.resnet34(weights="IMAGENET1K_V1")
            model.fc = nn.Identity()  # Truncamos la red para obtener el vector de features
            model.to(self.device)
            model.eval()
            return model
        except Exception as e:
            logger.error(f"Error cargando ResNet34: {e}")
            raise



    def _get_transforms(self) -> transforms.Compose:
        """Pipeline de preprocesamiento estándar para modelos ImageNet."""
        return transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
        ])
    


    def run_clustering_pipeline(self, image_bytes_list: List[bytes], n_clusters: int = 5
    ) -> Dict[str, Any]:
        """
        Ejecuta el pipeline completo de clustering visual.
        
        Args:
            image_bytes_list: Lista de imágenes en bytes.
            n_clusters: Número de clusters para K-Means.

        Returns:
            Diccionario con etiquetas, métricas y coordenadas 2D para visualización.
        """
        try:
            # 1. Extracción de Features (Deep Learning)
            features = self._extract_features(image_bytes_list)

            # 2. Escalado (StandardScaler)
            scaled_features = StandardScaler().fit_transform(features)

            # 3. Reducción de Dimensionalidad (PCA)
            # Retenemos el 95% de la varianza para eliminar ruido y maldición de la dimensionalidad
            pca = PCA(n_components=0.95, random_state=42)
            features_reduced = pca.fit_transform(scaled_features)

            # 4. Clustering (K-Means)
            kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
            labels = kmeans.fit_predict(features_reduced)

            # 5. Cálculo de Métricas de Calidad
            metrics = {
                "silhouette": float(silhouette_score(features_reduced, labels)),
                "inertia": float(kmeans.inertia_)
            }

            return {
                "success": True,
                "clusters": labels.tolist(),
                "metrics": metrics,
                # Coordenadas 2D para visualización en el Frontend
                "plot_coords": features_reduced[:, :2].tolist() 
            }

        except Exception as e:
            logger.exception("Error en pipeline de clustering visual")
            return {"success": False, "error": str(e)}

    def _extract_features(self, image_bytes_list: List[bytes]) -> np.ndarray:
        """Convierte imágenes raw -> Tensores -> Vectores de características."""
        features_list = []
        with torch.no_grad():
            for img_bytes in image_bytes_list:
                img = Image.open(BytesIO(img_bytes)).convert("RGB")
                tensor = self.transform(img).unsqueeze(0).to(self.device)
                embedding = self.feature_extractor(tensor)
                features_list.append(embedding.cpu().numpy().flatten())
        
        return np.array(features_list)