#!/bin/bash
# Verifica entorno sin crear .venv pesado
# Uso: bash .venv-check.sh
python3 -c "import fastapi, uvicorn, httpx, pydantic; print('✅ entorno OK')" 2>/dev/null \
  || echo "❌ faltan dependencias — ejecutar: pip install -r requirements.txt"
