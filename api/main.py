import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone

import mlflow
import mlflow.pyfunc
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel
from prometheus_client import (
    Counter,
    Histogram,
    generate_latest,
    CONTENT_TYPE_LATEST,
)
from starlette.responses import Response

from src.config import (
    MLFLOW_TRACKING_URI,
    REGISTERED_MODEL_NAME,
    MONITORING_DIR,
)
from src.features import FEATURE_COLUMNS


# =========================
# MÉTRICAS PROMETHEUS
# =========================

PREDICTION_COUNT = Counter(
    "mall_customer_prediction_count",
    "Número total de predicciones de segmentos de clientes",
)

PREDICTION_LATENCY = Histogram(
    "mall_customer_prediction_latency_seconds",
    "Latencia de predicción del modelo en segundos",
)

SEGMENT_COUNTER = Counter(
    "mall_customer_segment_predictions_total",
    "Predicciones por segmento",
    ["segment"],
)


# =========================
# MODELO GLOBAL
# =========================

model = None


def load_champion_model():
    global model
    mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
    model_uri = f"models:/{REGISTERED_MODEL_NAME}@champion"
    model = mlflow.pyfunc.load_model(model_uri)
    print("Modelo cargado correctamente")


# Cambio frente a la guía: @app.on_event("startup") está obsoleto en FastAPI;
# se usa "lifespan". Si MLflow no está arriba, la API arranca igual y lo informa.
@asynccontextmanager
async def lifespan(app: FastAPI):
    MONITORING_DIR.mkdir(parents=True, exist_ok=True)
    try:
        load_champion_model()
    except Exception as exc:  # noqa: BLE001
        print(f"No se pudo cargar el modelo desde MLflow ({MLFLOW_TRACKING_URI}): {exc}")
    yield


app = FastAPI(title="Mall Customers Classification API", lifespan=lifespan)


# =========================
# REQUEST MODEL
# =========================

class PredictionRequest(BaseModel):
    gender: str
    age: int
    annual_income_k: int
    spending_score: int


# =========================
# ROOT
# =========================

@app.get("/")
def root():
    return {"message": "Mall Customers API activa"}


# =========================
# HEALTH CHECK
# =========================

@app.get("/health")
def health():
    return {
        "status": "ok",
        "model": REGISTERED_MODEL_NAME,
        "alias": "champion",
        "model_loaded": model is not None,
    }


# =========================
# PREDICCIÓN
# =========================

@app.post("/predict")
def predict(request: PredictionRequest):
    start_time = time.time()

    if model is None:
        return {"error": "El modelo todavía no ha sido cargado"}

    gender_value = request.gender.strip().lower()

    if gender_value not in ["male", "female"]:
        return {"error": "gender debe ser Male o Female"}

    gender_encoded = 1 if gender_value == "male" else 0

    input_df = pd.DataFrame([{
        "gender": int(gender_encoded),
        "age": int(request.age),
        "annual_income_k$": int(request.annual_income_k),
        "spending_score_1_100": int(request.spending_score),
    }])

    # Asegurar tipos exactos para la firma del modelo en MLflow
    input_df = input_df.astype({
        "gender": "int64",
        "age": "int64",
        "annual_income_k$": "int64",
        "spending_score_1_100": "int64",
    })

    input_df = input_df[FEATURE_COLUMNS]

    prediction = int(model.predict(input_df)[0])

    latency = time.time() - start_time

    PREDICTION_COUNT.inc()
    PREDICTION_LATENCY.observe(latency)
    SEGMENT_COUNTER.labels(segment=str(prediction)).inc()

    log_prediction(input_df=input_df, prediction=prediction, latency=latency)

    return {
        "customer_segment": prediction,
        "message": f"El cliente pertenece al segmento {prediction}",
        "latency_seconds": latency,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


# =========================
# MÉTRICAS PROMETHEUS
# =========================

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


# =========================
# LOG PREDICCIONES
# =========================

def log_prediction(input_df: pd.DataFrame, prediction: int, latency: float):
    MONITORING_DIR.mkdir(parents=True, exist_ok=True)
    log_file = MONITORING_DIR / "api_predictions_log.csv"

    row = input_df.copy()
    row["customer_segment"] = prediction
    row["latency_seconds"] = latency
    row["timestamp"] = datetime.now(timezone.utc).isoformat()

    if log_file.exists():
        row.to_csv(log_file, mode="a", header=False, index=False)
    else:
        row.to_csv(log_file, index=False)
