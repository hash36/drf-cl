## CL Assignment (Django + DRF + Celery)

This repo is a small Django REST Framework service intended for interview/assignment review and for onboarding a new developer quickly.

It provides:

- Public health endpoint: `GET /health/`
- Public OpenAPI schema (JSON): `GET /openapi.json`
- Token-protected Polls API:
  - `GET/POST /api/v1/polls/questions/`
  - `GET/POST /api/v1/polls/choices/`
  - plus the usual DRF router detail endpoints
- Celery worker + beat (beat schedules a demo task hourly)

---

## Quick start (Docker Compose)

This is the easiest way to run the full stack (Postgres + Redis + web + worker + beat).

```bash
docker compose up -d --build
```

Verify:

```bash
curl -s http://localhost:8000/health/
curl -s http://localhost:8000/openapi.json | head
```

### Auth: create a token (Docker)

All API endpoints are protected by DRF Token auth by default **except** `/health/` and `/openapi.json`.

Create a user:

```bash
docker compose run --rm cl python manage.py createsuperuser
```

Create (or fetch) a token for that user:

```bash
docker compose run --rm cl python manage.py shell -c \
  "from django.contrib.auth import get_user_model; from rest_framework.authtoken.models import Token; \
u=get_user_model().objects.get(username='alice'); t,_=Token.objects.get_or_create(user=u); print(t.key)"
```

Call a protected endpoint:

```bash
TOKEN=...  # paste output from the command above
curl -H "Authorization: Token $TOKEN" http://localhost:8000/api/v1/polls/questions/
```

### Auth: create a superuser + token (Kubernetes)

Option A (recommended): run a management command in the running web pod.

```bash
POD=$(kubectl -n cl get pod -l app.kubernetes.io/component=web -o name | head -n1)
kubectl -n cl exec -it "$POD" -- python manage.py createsuperuser
kubectl -n cl exec -it "$POD" -- python manage.py shell -c \
  "from django.contrib.auth import get_user_model; from rest_framework.authtoken.models import Token; \
u=get_user_model().objects.get(username='admin'); t,_=Token.objects.get_or_create(user=u); print(t.key)"
```

Option B (local clusters only): enable the Helm bootstrap Job that creates/updates a superuser and ensures a DRF token exists.

```bash
helm upgrade --install cl deploy/helm/cl \
  --namespace cl --create-namespace \
  --wait --timeout 5m \
  --set config.adminBootstrap.enabled=true \
  --set config.adminBootstrap.username=admin \
  --set config.adminBootstrap.password='change-me' \
  --set config.adminBootstrap.email='' \
  --set config.adminBootstrap.forcePassword='0' \
  --set config.adminBootstrap.printToken='0'
```

Note: printing tokens into Job logs is a security risk. Prefer `printToken='0'` and fetch/create the token via `kubectl exec` when needed.

By default, the bootstrap Job is kept (so you can inspect logs in a local cluster). You can delete it manually after use.

---

## Kubernetes (kind) + Helm

This repo ships a Helm chart that deploys:

- Django web (Gunicorn)
- Celery worker
- Celery beat
- PostgreSQL (Bitnami chart dependency)
- Redis (standalone manifest by default; optional Bitnami chart dependency)

The workflow is designed for a local cluster (kind) with **locally built images**.

### Prerequisites

- Docker
- kind
- kubectl
- Helm v3

### 1) Create a kind cluster

```bash
kind create cluster --name cl
kubectl cluster-info --context kind-cl
```

### 2) Build the app image locally

From the repo root:

```bash
docker build -f deploy/Dockerfile -t cl:latest .
```

### 3) Load the image into kind

```bash
kind load docker-image cl:latest --name cl
```

### 4) Install/upgrade via Helm

Fetch chart dependencies (Postgres/Redis charts):

```bash
helm dependency update deploy/helm/cl
```

Install:

```bash
helm upgrade --install cl deploy/helm/cl \
  --namespace cl --create-namespace \
  --wait --timeout 5m \
  --set image.repository=cl \
  --set image.tag=latest \
  --set image.pullPolicy=IfNotPresent \
  --set config.django.secretKey=change-me \
  --set config.django.allowedHosts='*'
```

### 5) Access the service

Port-forward the web service:

```bash
kubectl -n cl port-forward svc/cl-cl 8000:8000
```

Then:

```bash
curl -s http://localhost:8000/health/
curl -s http://localhost:8000/openapi.json | head
```

Notes:

- This chart intentionally keeps things simple for local use.
- The chart runs migrations as a Helm hook Job (`*-migrate`) using an advisory DB lock (see `deploy/migrate-with-lock.sh`).
- The long-running web/worker/beat pods set `RUN_MIGRATIONS=0` so they don’t run migrations on startup.
- Keep Celery Beat at 1 replica: scaling Beat >1 will double-schedule periodic tasks.

Redis note:

- By default, the chart deploys a simple single-pod Redis via the templates (`redisStandalone.enabled: true`).
- If you prefer the Bitnami Redis dependency chart instead, set `redisStandalone.enabled=false` and `bitnamiRedis.enabled=true`.

---

## Local development (uv)

Prereqs:

- Python 3.12+
- `uv`

Install deps:

```bash
uv sync
```

Run Postgres + Redis (recommended):

```bash
docker compose up -d db redis
```

Run the dev server:

```bash
uv run python manage.py migrate
uv run python manage.py runserver
```

Note: the default DB settings use Postgres (see `POSTGRES_*` env vars). If you run outside Docker, make sure Postgres is available.

---

## Endpoints

- `GET /health/` (public)
- `GET /openapi.json` (public)
- Polls API (token required):
  - `/api/v1/polls/questions/`
  - `/api/v1/polls/choices/`

---

## Background tasks (Celery)

Docker Compose runs:

- `cl-worker`: Celery worker (`celery -A config worker ...`)
- `cl-beat`: Celery beat (`celery -A config beat ...`)

Beat schedule is configured in `config/settings/base.py` and triggers `apps.polls.tasks.create_random_question` hourly.

Note: Celery Beat should run as a single instance. Running multiple beat replicas will schedule the same periodic tasks multiple times.

---

## Tests

Run tests in Docker:

```bash
docker compose run --rm cl python manage.py test --noinput
```

Run tests locally (uv):

```bash
uv run python manage.py test --noinput
```

---

## Lint (Ruff)

Run locally:

```bash
uv sync --extra dev
uv run ruff check .
```

CI: GitHub Actions runs Ruff on every push and PR (see `.github/workflows/ruff.yml`).

---

## Configuration

Key environment variables:

- `DJANGO_SETTINGS_MODULE` (defaults to `config.settings.development` in manage.py)
- `DJANGO_SECRET_KEY` and `DJANGO_ALLOWED_HOSTS` are required in `config.settings.production`
- `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`
- `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND`

