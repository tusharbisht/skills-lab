#!/bin/bash
cd "$(dirname "$0")/backend"
source "$(dirname "$0")/.venv/bin/activate"
exec uvicorn main:app --reload --port 8000
