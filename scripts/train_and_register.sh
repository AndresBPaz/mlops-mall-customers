#!/usr/bin/env bash
# Con MLflow corriendo: entrena, registra el mejor modelo y prueba una predicción
set -e
cd "$(dirname "$0")/.."
source .venv/bin/activate
python -m src.train
python -m src.register_model
python -m src.predict
