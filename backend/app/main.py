from contextlib import asynccontextmanager
from fastapi import FastAPI, BackgroundTasks, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.openapi.utils import get_openapi

from app.core.config import settings
from app.core.logging import configure_logging
from app.core.middleware import ErrorHandlerMiddleware, LoggingMiddleware
from app.core.rate_limiter import init_rate_limiter, rate_limit, limiter
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler
from app.core.metrics import setup_metrics
from app.api.main import api_router
from app.tasks import example_background_task

# Configure logging
configure_logging()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    if settings.ENABLE_METRICS:
        setup_metrics(app)
    await init_rate_limiter()
    yield
    # Shutdown
    pass

# Custom OpenAPI schema with security definitions
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        description="FastAPI React Starter with comprehensive features",
        routes=app.routes,
    )
    
    # Add security schemes
    openapi_schema["components"]["securitySchemes"] = {
        "OAuth2PasswordBearer": {
            "type": "oauth2",
            "flows": {
                "password": {
                    "tokenUrl": f"{settings.API_V1_STR}/auth/login",
                    "scopes": {
                        "read": "Read access",
                        "write": "Write access", 
                        "admin": "Admin access",
                    },
                }
            },
        },
        "HTTPBearer": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        },
    }
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
)

# Set custom OpenAPI schema
app.openapi = custom_openapi

# Add rate limiter
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Add middleware (order matters!)
app.add_middleware(ErrorHandlerMiddleware)
app.add_middleware(LoggingMiddleware)

# Set up CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
async def root():
    return {
        "message": "FastAPI React Starter API", 
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": settings.VERSION}

@app.post("/test-background-task")
async def test_background_task(
    background_tasks: BackgroundTasks,
    message: str = "Hello from background task!",
):
    """Test endpoint for background tasks with rate limiting."""
    task = example_background_task.delay(message)
    return {"task_id": task.id, "message": "Background task started"}