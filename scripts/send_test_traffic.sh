#!/usr/bin/env bash
# Envía 30 predicciones de prueba para ver datos en Prometheus/Grafana
for i in $(seq 1 30); do
  AGE=$((18 + RANDOM % 50)); INC=$((15 + RANDOM % 120)); SC=$((1 + RANDOM % 99))
  if [ $((RANDOM % 2)) -eq 0 ]; then G=Male; else G=Female; fi
  curl -s -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" \
    -d "{\"gender\":\"$G\",\"age\":$AGE,\"annual_income_k\":$INC,\"spending_score\":$SC}"; echo
  sleep 1
done
