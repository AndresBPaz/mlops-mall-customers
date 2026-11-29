#!/usr/bin/env bash
# Terminal 1: servidor MLflow. En macOS el puerto 5000 lo usa AirPlay -> usamos 5001.
cd "$(dirname "$0")/.."
source .venv/bin/activate
export MLFLOW_DISABLE_TELEMETRY=true
mlflow server --host 127.0.0.1 --port 5001
