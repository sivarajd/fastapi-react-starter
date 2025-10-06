#!/bin/bash

set -e

# Build Docker images
docker-compose build

echo "Build completed successfully!"