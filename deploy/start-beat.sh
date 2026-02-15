#!/usr/bin/env sh
set -eu

if [ "${RUN_MIGRATIONS:-1}" != "0" ]; then
	echo "[startup] applying migrations (beat)..."
	/app/deploy/migrate-with-lock.sh
else
	echo "[startup] skipping migrations (beat) (RUN_MIGRATIONS=0)"
fi

echo "[startup] starting celery beat..."
exec celery -A config beat -l "${CELERY_LOG_LEVEL:-info}"
