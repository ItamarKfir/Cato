FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY pyproject.toml README.md /app/
COPY backend /app/backend
COPY frontend /app/frontend
COPY config.yaml /app/config.yaml
COPY Docs /app/Docs
COPY data /app/data

RUN pip install --no-cache-dir '.[observability,test]'

EXPOSE 8000 8501

