#!/usr/bin/env bash
# Terminal 2: API. --host 0.0.0.0 para que Prometheus (en Docker) pueda leer /metrics
cd "$(dirname "$0")/.."
source .venv/bin/activate
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
