FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install uv for dependency syncing
RUN pip install --no-cache-dir uv

# Install dependencies first (better layer caching)
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

# Copy application code
COPY . .

# Use the project's venv by default
ENV PATH="/app/.venv/bin:$PATH" \
    DJANGO_SETTINGS_MODULE=config.settings.production

# Ensure startup scripts are executable
RUN chmod +x /app/deploy/*.sh

EXPOSE 8000

# Run migrations, then start gunicorn
CMD ["/app/deploy/start-web.sh"]
