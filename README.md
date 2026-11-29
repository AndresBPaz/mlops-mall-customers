# Universidad Autonoma de Occiente
## GESTION DE PROYECTO EN IA Y CD - 2 - (2026-2S)

## MLOps Mall Customers (versión macOS)

Proyecto MLOps completo: segmentación de clientes con KMeans, clasificadores supervisados
registrados en MLflow, API con FastAPI, frontend con Streamlit y monitoreo con Prometheus + Grafana.

Basado en la guía de Juan Manuel Núñez Velasco (Medium), adaptada de Windows a macOS.

Integrantes: 
 - Andres David Bolaños.
 - Eliana Ordoñez.

## Diferencias frente a la guía (Windows)

| Guía (Windows) | Este proyecto (macOS) | Motivo |
|---|---|---|
| `.venv\Scripts\activate` | `source .venv/bin/activate` | Shell zsh/bash |
| `New-Item archivo -ItemType File` | `touch archivo` | No hay PowerShell |
| MLflow en el puerto **5000** | MLflow en el puerto **5001** | En macOS el puerto 5000 lo usa el Receptor AirPlay |
| `uvicorn ... --host 127.0.0.1` | `uvicorn ... --host 0.0.0.0` | Prometheus en Docker debe alcanzar la API |
| Grafana configurado a mano | Datasource y dashboard aprovisionados | Se levanta listo con `docker compose up -d` |

## Cómo correrlo

```bash
./scripts/setup_mac.sh            # venv + dependencias + datos + clustering
./scripts/run_mlflow.sh           # Terminal 1  -> http://127.0.0.1:5001
./scripts/train_and_register.sh   # entrena, registra el champion y predice
./scripts/run_api.sh              # Terminal 2  -> http://127.0.0.1:8000/docs
./scripts/run_streamlit.sh        # Terminal 3  -> http://localhost:8501
docker compose up -d              # Prometheus :9090 y Grafana :3000 (admin/admin)
./scripts/send_test_traffic.sh    # genera predicciones para ver el dashboard
pytest                            # pruebas
```

Si prefieres usar el puerto 5000, desactiva AirPlay en *Ajustes del Sistema → General →
AirDrop y Handoff → Receptor AirPlay* y exporta `MLFLOW_TRACKING_URI=http://127.0.0.1:5000`.

## Estructura

```
api/main.py                 API FastAPI (/, /health, /predict, /metrics)
app/streamlit_app.py        Frontend
src/                        config, data, features, clustering, train, register_model, predict
tests/test_api.py           Pruebas
docker/prometheus.yml       Scrape de la API
docker/grafana/             Aprovisionamiento de Grafana (datasource + dashboard)
docker-compose.yml          Prometheus + Grafana
reports/                    Figuras y métricas generadas
```
