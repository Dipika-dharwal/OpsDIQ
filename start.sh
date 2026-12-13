#!/bin/sh
set -eu
cd "$(dirname "$0")"
. .venv/bin/activate
if [ ! -f frontend/dist/index.html ]; then
  (cd frontend && npm run build)
fi
export LANGSMITH_TRACING=false LANGCHAIN_TRACING_V2=false
exec python -m uvicorn app.api.main:app --app-dir backend --host 127.0.0.1 --port "${OPSDIQ_PORT:-5173}" --no-access-log
