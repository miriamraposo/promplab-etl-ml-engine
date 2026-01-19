# Extracto portfolio


import pandas as pd
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.preprocessing import OrdinalEncoder, LabelEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, r2_score, mean_squared_error, mean_absolute_error
import joblib
from io import BytesIO

# --- Transformador Ordinal robusto y clone-safe ---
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
    


# --- Servicio de predicción básico ---
class PredictionService:
    """
    Servicio integral para entrenamiento y predicción de modelos ML.
    - Soporta regresión y clasificación.
    - Pipeline incluye preprocesamiento y modelo.
    """
    def __init__(self):
        self.models = {
            "clasificacion": {"Random Forest": RandomForestClassifier(random_state=42)},
            "regresion": {"Random Forest": RandomForestRegressor(random_state=42)},
        }

    def train_model(self, df: pd.DataFrame, target_col: str, model_name: str, problem_type: str = "regresion") -> dict:
        """
        Entrena un modelo de ML sobre un DataFrame dado.

        Args:
            df: DataFrame con features + target.
            target_col: Nombre de la columna objetivo.
            model_name: Nombre del modelo a usar ('Random Forest').
            problem_type: 'clasificacion' o 'regresion'.

        Returns:
            dict con:
                - pipeline: pipeline entrenado (preprocesamiento + modelo)
                - metrics: diccionario con métricas de evaluación
        """
        X = df.drop(columns=[target_col])
        y = df[target_col]

        # Pipeline simple con ColumnTransformer mínimo
        numeric_features = X.select_dtypes(include=np.number).columns
        preprocessor = ColumnTransformer(transformers=[
            ('num', Pipeline([('imputer', 'passthrough')]), numeric_features)
        ])

        model = self.models[problem_type][model_name]
        pipeline = Pipeline(steps=[('preprocessor', preprocessor), ('model', model)])

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)
        pipeline.fit(X_train, y_train)
        y_pred = pipeline.predict(X_test)

        if problem_type == "regresion":
            metrics = {
                "r2_score": r2_score(y_test, y_pred),
                "rmse": mean_squared_error(y_test, y_pred, squared=False),
                "mae": mean_absolute_error(y_test, y_pred)
            }
        else:
            metrics = {"accuracy": accuracy_score(y_test, y_pred)}

        return {"pipeline": pipeline, "metrics": metrics}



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
