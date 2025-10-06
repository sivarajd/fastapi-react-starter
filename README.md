# FastAPI + React Starter

This repository is a generic starter template for building modern web applications with a FastAPI backend and a React (Vite + TypeScript) frontend. It includes a simple Docker configuration, sensible defaults for local development, and example routes/components to get you started quickly.

This template is intentionally generic — remove or extend the example modules and replace placeholder configuration as needed for your project.

## What you get

### Backend Features
- **FastAPI backend** with comprehensive authentication & authorization
- **JWT & OAuth2** authentication with refresh tokens
- **Social login** support (Google, GitHub)
- **Multi-factor authentication (MFA)** with TOTP
- **Database migrations** with Alembic
- **Environment-based settings** using Pydantic BaseSettings
- **Rate limiting** with Redis backend
- **Structured logging** with request tracing
- **Prometheus metrics** and monitoring
- **Error handling middleware** with proper error responses
- **CORS configuration** for cross-origin requests
- **Email sending** utility with background tasks
- **Background task support** with Celery
- **Production-ready server** config (Gunicorn/Uvicorn)
- **Comprehensive OpenAPI** documentation with security schemes

### Frontend Features
- React + Vite frontend with a minimal example app

### Infrastructure
- Docker Compose for local development (Postgres + Redis + Celery)
- PyProject configuration with common dev tools (pytest, black, isort)
- Production-ready deployment configuration
- Comprehensive test suite

## Quick start (Docker)

Prerequisites: Docker and Docker Compose.

> NOTE: When developing locally using Docker, libraries installed inside the containers are isolated from your host system, which can cause your IDE to show library warnings or fail to provide code completion. Using VS Code Dev Containers (or a similar setup) connects your IDE directly to the container environment, making all installed libraries visible and resolving these issues. If you prefer not to use Dev Containers, follow the local development instructions below.

1. Copy environment template and edit values:

```bash
cp .env.example .env
# Edit .env to set POSTGRES_USER, POSTGRES_PASSWORD, etc.
```

2. Start services:

```bash
docker-compose up --build
```

3. Open the apps:

- Frontend: http://localhost
- Backend API: http://localhost:8000
- API docs: http://localhost:8000/docs
- Metrics: http://localhost:8000/metrics
- Celery Flower (task monitoring): http://localhost:5555 (Not working currently)

## Development (local)

Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Frontend

```bash
cd frontend
npm install
npm run dev
```

## Run tests

Backend tests use pytest. From the `backend/` directory run:

```bash
pytest -q
```

If you prefer Docker for tests, create a test service or run pytest inside the backend container.

## Backend Features Documentation

### Authentication & Authorization
- **JWT tokens** with access and refresh token support
- **OAuth2 social login** (Google, GitHub) - configure client IDs in `.env`
- **Multi-factor authentication** with TOTP (Time-based One-Time Password)
- **Role-based access control** with user roles and permissions
- **Password reset** functionality with email notifications

### Rate Limiting
- Configurable rate limiting per endpoint
- User-based and IP-based limiting
- Redis backend for distributed rate limiting

### Background Tasks
- **Celery** integration for async task processing
- **Email sending** in background tasks
- **Flower** monitoring dashboard at http://localhost:5555 (Not working)
- Start worker: `celery -A app.core.celery_app worker --loglevel=info`

### Monitoring & Logging
- **Structured logging** with request IDs and correlation
- **Prometheus metrics** at `/metrics` endpoint
- **Health checks** and application monitoring
- **Error tracking** with proper error handling middleware

### Database
- **Alembic migrations** - run with `alembic upgrade head`
- **PostgreSQL** with SQLAlchemy ORM
- **Redis** for caching and session storage

### Production Deployment
- **Gunicorn** configuration for production
- **Environment-based settings** with Pydantic
- **Docker** multi-stage builds
- **SSL/TLS** support configuration

### API Documentation
- **OpenAPI/Swagger** with security schemes
- **Interactive docs** at `/docs`
- **ReDoc** documentation at `/redoc`

## Environment Configuration

Key environment variables to configure:

```bash
# Security
SECRET_KEY=your-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=480

# OAuth2 (optional)
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
GITHUB_CLIENT_ID=your-github-client-id
GITHUB_CLIENT_SECRET=your-github-client-secret

# Email (optional)
SMTP_HOST=smtp.gmail.com
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
EMAILS_FROM_EMAIL=noreply@yourapp.com

# Monitoring
ENABLE_METRICS=true
LOG_LEVEL=INFO

# Production
ENVIRONMENT=production
WEB_CONCURRENCY=4
```

## API Endpoints

### Authentication
- `POST /api/v1/auth/login` - Login with email/password
- `POST /api/v1/auth/signup` - Create new user account
- `POST /api/v1/auth/refresh` - Refresh access token
- `POST /api/v1/auth/password-recovery/{email}` - Request password reset
- `POST /api/v1/auth/reset-password` - Reset password with token

### MFA
- `POST /api/v1/auth/mfa/setup` - Setup MFA for user
- `POST /api/v1/auth/mfa/confirm` - Confirm MFA setup
- `POST /api/v1/auth/mfa/disable` - Disable MFA
- `POST /api/v1/auth/login/mfa` - Complete MFA login

### OAuth2
- `GET /api/v1/oauth/login/{provider}` - Initiate OAuth login
- `GET /api/v1/oauth/callback/{provider}` - OAuth callback handler

### Monitoring
- `GET /health` - Health check endpoint
- `GET /metrics` - Prometheus metrics
- `POST /test-background-task` - Test background task processing

## Customize

Replace the example routes, components, and configuration with your application-specific code. The project is structured to be easy to extend.

## License

This template is provided under the MIT License.