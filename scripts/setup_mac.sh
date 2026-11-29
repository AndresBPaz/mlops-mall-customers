#!/usr/bin/env bash
# Prepara el entorno en macOS (Intel o Apple Silicon)
set -e
cd "$(dirname "$0")/.."
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m src.data
python -m src.clustering
echo "Listo. Ahora en otra terminal: ./scripts/run_mlflow.sh"
