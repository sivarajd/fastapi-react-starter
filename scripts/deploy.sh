#!/bin/bash

set -e

# Pull latest changes
git pull

# Build Docker images
./scripts/build.sh

# Run database migrations
docker-compose run --rm backend alembic upgrade head

# Restart services
docker-compose down
docker-compose up -d

echo "Deployment completed successfully!"