# Extracto portfolio



"""
Ejemplo de pipeline de Machine Learning con buenas prácticas.

Este archivo tiene fines demostrativos:
- Muestra cómo entrenar un modelo de ML de forma segura
- Evita data leakage usando Pipeline + train/test split
- Sirve como base extensible para escenarios productivos

Para mantener claridad, el ejemplo se mantiene simple.
Técnicas avanzadas como SMOTE, CV estratificado o tuning
se aplican en el core del proyecto.
"""

import pandas as pd
import numpy as np

from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import accuracy_score, r2_score, mean_squared_error, mean_absolute_error
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.preprocessing import OrdinalEncoder, LabelEncoder
import joblib
from io import BytesIO

# --- Transformador Ordinal robusto y clone-safe ---
#Incluye ejemplos de transformers custom usados en el proyecto

class PredefinedOrdinalEncoder(BaseEstimator, TransformerMixin):
    """
    Codificador ordinal seguro para producción.
    - Permite manejar categorías nuevas sin romper el pipeline.
    - Soporta mapas de negocio predefinidos (ej: 'Bajo' < 'Medio' < 'Alto').
    """
    def __init__(self, ordinal_maps: dict):
        self.ordinal_maps = ordinal_maps

    def fit(self, X: pd.DataFrame, y=None):
        self.encoders_ = {}
        for col in X.columns:
            if col.lower() in self.ordinal_maps:
                self.encoders_[col] = self.ordinal_maps[col.lower()]
            else:
                encoder = OrdinalEncoder(handle_unknown='use_encoded_value', unknown_value=-1, dtype=int)
                encoder.fit(X[[col]].dropna())
                self.encoders_[col] = encoder
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        X_transformed = X.copy()
        for col, enc in self.encoders_.items():
            if isinstance(enc, dict):
                X_transformed[col] = X_transformed[col].str.lower().map(enc).fillna(-1).astype(int)
            else:
                X_transformed[col] = enc.transform(X[[col]])
        return X_transformed
    


# --- LabelEncoder seguro para pipelines ---
class SafeLabelEncoder(BaseEstimator, TransformerMixin):
    """
    LabelEncoder seguro.
    - Convierte labels a enteros.
    - Categorías no vistas se mapean a -1.
    """
    def fit(self, y, X=None):
        self.encoder_ = LabelEncoder()
        self.encoder_.fit(pd.Series(y).dropna())
        return self

    def transform(self, y, X=None):
        y_array = pd.Series(y)
        transformed = y_array.map(lambda x: self.encoder_.transform([x])[0] if x in self.encoder_.classes_ else -1)
        return transformed
    



class MLTrainingService:
    """
    Servicio simple de entrenamiento de modelos ML.
    Soporta clasificación y regresión usando pipelines.
    """

    def __init__(self, random_state: int = 42):
        self.random_state = random_state
        self.models = {
            "clasificacion": RandomForestClassifier(
                n_estimators=200,
                random_state=random_state,
                n_jobs=-1
            ),
            "regresion": RandomForestRegressor(
                n_estimators=200,
                random_state=random_state,
                n_jobs=-1
            )
        }

    def train_model(
        self,
        df: pd.DataFrame,
        target_col: str,
        problem_type: str = "regresion"
    ) -> dict:
        """
        Entrena un modelo de ML a partir de un DataFrame.

        Args:
            df: DataFrame con features y target.
            target_col: nombre de la columna objetivo.
            problem_type: 'clasificacion' o 'regresion'.

        Returns:
            dict con pipeline entrenado y métricas.
        """

        if target_col not in df.columns:
            raise ValueError(f"La columna target '{target_col}' no existe.")

        X = df.drop(columns=[target_col])
        y = df[target_col]

        # Separación de tipos de columnas
        numeric_features = X.select_dtypes(include=np.number).columns.tolist()
        categorical_features = X.select_dtypes(exclude=np.number).columns.tolist()

        # Pipelines de preprocesamiento
        numeric_pipeline = Pipeline(steps=[
            ("imputer", SimpleImputer(strategy="median"))
        ])

        categorical_pipeline = Pipeline(steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore"))
        ])

        preprocessor = ColumnTransformer(transformers=[
            ("num", numeric_pipeline, numeric_features),
            ("cat", categorical_pipeline, categorical_features)
        ])

        model = self.models.get(problem_type)
        if model is None:
            raise ValueError("problem_type debe ser 'clasificacion' o 'regresion'.")

        pipeline = Pipeline(steps=[
            ("preprocessor", preprocessor),
            ("model", model)
        ])

        # Split previo para evitar data leakage
        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=0.25,
            random_state=self.random_state,
            stratify=y if problem_type == "clasificacion" else None
        )

        pipeline.fit(X_train, y_train)
        y_pred = pipeline.predict(X_test)

        # Métricas
        if problem_type == "clasificacion":
            #En el core del proyecto se calculan métricas completas (precision, recall, F1, matriz de confusión).
            metrics = {
                "accuracy": float(accuracy_score(y_test, y_pred))
            }
        else:
            metrics = {
                "r2_score": float(r2_score(y_test, y_pred)),
                "rmse": float(mean_squared_error(y_test, y_pred, squared=False)),
                "mae": float(mean_absolute_error(y_test, y_pred))
            }

        return {
            "pipeline": pipeline,
            "metrics": metrics
        }


# -------------------------
# Ejemplo de uso
# -------------------------
if __name__ == "__main__":
    # Dataset ficticio de ejemplo
    data = {
        "edad": [25, 32, 47, 51, 62],
        "ingresos": [30000, 45000, 80000, 62000, 90000],
        "segmento": ["A", "B", "A", "C", "B"],
        "compra": [0, 1, 1, 0, 1]
    }

    df = pd.DataFrame(data)

    service = MLTrainingService()
    result = service.train_model(
        df=df,
        target_col="compra",
        problem_type="clasificacion"
    )

    print("Métricas:", result["metrics"])


# --- Predicción con pipeline serializado ---
def make_prediction(serialized_model_bytes: bytes, input_data: dict):
    """
    Realiza predicción a partir de un pipeline serializado.

    Args:
        serialized_model_bytes: bytes del pipeline entrenado.
        input_data: diccionario de input, con columnas coincidentes.

    Returns:
        Predicción del modelo.
    """
    artifacts = joblib.load(BytesIO(serialized_model_bytes))
    pipeline = artifacts["pipeline"]
    df = pd.DataFrame(input_data, index=[0])
    prediction = pipeline.predict(df)[0]
    return prediction
