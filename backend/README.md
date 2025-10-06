# Backend

This is the backend component. It's built with FastAPI and provides a RESTful API for the frontend and mobile applications.

## Features

- **FastAPI Framework**: High-performance, easy to learn, fast to code, ready for production
- **SQLAlchemy ORM**: Object-Relational Mapping for database interactions
- **Alembic Migrations**: Database schema version control
- **Pydantic Models**: Data validation and settings management
- **JWT Authentication**: Secure authentication with OAuth 2.0 and JWT tokens
- **RBAC**: Role-Based Access Control for authorization
- **OpenAPI Documentation**: Automatic API documentation with Swagger UI

## Project Structure

```
backend/
├── app/                    # Application package
│   ├── __init__.py
│   ├── main.py             # FastAPI application entry point
│   ├── models.py           # SQLAlchemy models
│   ├── crud.py             # CRUD operations
│   ├── utils.py            # Utility functions
│   ├── initial_data.py     # Initial data setup
│   ├── backend_pre_start.py # Pre-start script
│   ├── tests_pre_start.py  # Pre-start script for tests
│   ├── alembic/            # Database migrations
│   ├── api/                # API endpoints
│   ├── core/               # Core functionality
│   ├── modules/            # Business logic modules
│   └── email-templates/    # Email templates
├── scripts/                # Backend scripts
├── tests/                  # Test suite
├── .dockerignore           # Docker ignore file
├── .gitignore              # Git ignore file
├── alembic.ini             # Alembic configuration
├── Dockerfile              # Docker configuration
├── pyproject.toml          # Python project configuration
└── README.md               # Backend documentation
```

## Development Setup

### Prerequisites

- Python 3.11+
- PostgreSQL 14+
- Redis 6+

### Installation

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -e ".[dev]"
   ```

3. Set up environment variables:
   ```bash
   export POSTGRES_SERVER=localhost
   export POSTGRES_USER=postgres
   export POSTGRES_PASSWORD=postgres
   export POSTGRES_DB=myappdb
   export REDIS_HOST=localhost
   export SECRET_KEY=your-secret-key
   ```

4. Run database migrations:
   ```bash
   alembic upgrade head
   ```

5. Create initial data:
   ```bash
   python -m app.initial_data
   ```

6. Run the application:
   ```bash
   uvicorn app.main:app --reload
   ```

7. Access the API documentation:
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## Testing

Run tests with pytest:

```bash
pytest
```

Run tests with coverage:

```bash
pytest --cov=app
```

## API Documentation

The API documentation is automatically generated and available at:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Database Migrations

Create a new migration:

```bash
alembic revision --autogenerate -m "Description of the migration"
```

Apply migrations:

```bash
alembic upgrade head
```

Revert migrations:

```bash
alembic downgrade -1
```