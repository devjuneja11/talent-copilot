#!/bin/sh
set -eu

alembic upgrade head
python -m scripts.seed || echo "Warning: seed script exited with non-zero status; continuing startup."
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
