#!/usr/bin/env bash
# Terminal 3: frontend
cd "$(dirname "$0")/.."
source .venv/bin/activate
streamlit run app/streamlit_app.py
