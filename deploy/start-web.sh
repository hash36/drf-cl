#!/usr/bin/env sh
set -eu

if [ "${RUN_MIGRATIONS:-1}" != "0" ]; then
  echo "[startup] applying migrations..."
  /app/deploy/migrate-with-lock.sh
else
  echo "[startup] skipping migrations (RUN_MIGRATIONS=0)"
fi

echo "[startup] starting gunicorn..."
exec gunicorn config.wsgi:application \
  --bind "0.0.0.0:${PORT:-8000}" \
  --workers "${WEB_CONCURRENCY:-2}" \
  --access-logfile - \
  --error-logfile - \
  --log-level "${GUNICORN_LOG_LEVEL:-info}"
