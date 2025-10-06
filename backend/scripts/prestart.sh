#!/bin/bash
set -e

echo "Starting FastAPI React Starter backend..."

# Wait for database to be ready
echo "Waiting for database..."
while ! pg_isready -h ${POSTGRES_SERVER:-db} -p ${POSTGRES_PORT:-5432} -U ${POSTGRES_USER:-postgres}; do
  echo "Database is unavailable - sleeping"
  sleep 1
done
echo "Database is up!"

# Wait for Redis to be ready
echo "Waiting for Redis..."
python -c "
import time
import redis
import os

while True:
    try:
        r = redis.Redis(host=os.getenv('REDIS_HOST', 'redis'), port=int(os.getenv('REDIS_PORT', '6379')))
        r.ping()
        print('Redis is ready!')
        break
    except redis.ConnectionError:
        print('Redis is unavailable - sleeping')
        time.sleep(1)
"

# Run database migrations
echo "Running database migrations..."
alembic upgrade head

# Start the application
if [ "$ENVIRONMENT" = "production" ]; then
  echo "Starting production server with Gunicorn..."
  exec gunicorn app.main:app -c gunicorn.conf.py
else
  echo "Starting development server with Uvicorn..."
  exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
fi