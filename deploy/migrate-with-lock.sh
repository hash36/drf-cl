#!/usr/bin/env sh
set -eu

# Runs `python manage.py migrate --noinput` under a PostgreSQL advisory lock
# to prevent concurrent startup races across multiple containers/pods.

python - <<'PY'
import os
import subprocess
import time

import psycopg

LOCK_ID = int(os.environ.get("DJANGO_MIGRATION_LOCK_ID", "424242"))
TIMEOUT = float(os.environ.get("DB_WAIT_TIMEOUT", "60"))

dsn = {
    "host": os.environ.get("POSTGRES_HOST", "db"),
    "port": int(os.environ.get("POSTGRES_PORT", "5432")),
    "dbname": os.environ.get("POSTGRES_DB", "cl"),
    "user": os.environ.get("POSTGRES_USER", "cl"),
    "password": os.environ.get("POSTGRES_PASSWORD", "cl"),
}

deadline = time.time() + TIMEOUT

while True:
    try:
        with psycopg.connect(**dsn) as conn:
            conn.autocommit = True
            with conn.cursor() as cur:
                cur.execute("SELECT pg_advisory_lock(%s)", (LOCK_ID,))
            try:
                subprocess.run(["python", "manage.py", "migrate", "--noinput"], check=True)
            finally:
                with conn.cursor() as cur:
                    cur.execute("SELECT pg_advisory_unlock(%s)", (LOCK_ID,))
        break
    except Exception as exc:
        if time.time() >= deadline:
            raise SystemExit(f"[startup] migrate-with-lock failed: {exc!r}")
        time.sleep(1)
PY
