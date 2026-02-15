#!/usr/bin/env sh
set -eu

if [ "${RUN_MIGRATIONS:-1}" != "0" ]; then
	echo "[startup] applying migrations (worker)..."
	/app/deploy/migrate-with-lock.sh
else
	echo "[startup] skipping migrations (worker) (RUN_MIGRATIONS=0)"
fi

echo "[startup] starting celery worker..."
exec celery -A config worker -l "${CELERY_LOG_LEVEL:-info}"
