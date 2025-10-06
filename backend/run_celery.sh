#!/bin/bash

# Start Celery worker
echo "Starting Celery worker..."
celery -A app.core.celery_app worker --loglevel=info --concurrency=4

# To start Celery with Flower monitoring:
# celery -A app.core.celery_app worker --loglevel=info &
# celery -A app.core.celery_app flower --port=5555