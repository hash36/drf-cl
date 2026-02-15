#!/usr/bin/env sh
set -eu

# Wait until Django can open a DB cursor.
# Uses Django settings configured via DJANGO_SETTINGS_MODULE + POSTGRES_* env.
python - <<'PY'
import os
import time

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    os.environ.get("DJANGO_SETTINGS_MODULE", "config.settings.production"),
)

deadline = time.time() + float(os.environ.get("DB_WAIT_TIMEOUT", "60"))

while True:
    try:
        import django

        django.setup()
        from django.db import connections

        with connections["default"].cursor() as cursor:
            cursor.execute("SELECT 1")
        print("[startup] database is ready")
        raise SystemExit(0)
    except Exception as exc:
        if time.time() >= deadline:
            print(f"[startup] database not ready in time: {exc!r}")
            raise SystemExit(1)
        time.sleep(1)
PY
