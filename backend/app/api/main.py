from fastapi import APIRouter

from app.api.routes import auth, oauth

api_router = APIRouter()

# Include route modules
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(oauth.router, prefix="/oauth", tags=["oauth"])

# Additional route modules will be added here as they are implemented
# api_router.include_router(appointments.router, prefix="/appointments", tags=["appointments"])
# api_router.include_router(customers.router, prefix="/customers", tags=["customers"])
# api_router.include_router(managers.router, prefix="/managers", tags=["managers"])
# api_router.include_router(employees.router, prefix="/employees", tags=["employees"])
# api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
# api_router.include_router(messaging.router, prefix="/messages", tags=["messaging"])
# api_router.include_router(emr.router, prefix="/integration", tags=["emr-integration"])