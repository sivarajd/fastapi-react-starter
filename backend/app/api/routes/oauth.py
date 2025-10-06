from datetime import timedelta
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.api import deps
from app.core import security
from app.core.config import settings
from app.core.oauth import oauth, get_oauth_user_info

router = APIRouter()

@router.get("/login/{provider}")
async def oauth_login(provider: str, request: Request):
    """Initiate OAuth login with provider (google, github)."""
    if provider not in ['google', 'github']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported OAuth provider"
        )
    
    client = getattr(oauth, provider, None)
    if not client:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"OAuth provider {provider} not configured"
        )
    
    redirect_uri = request.url_for('oauth_callback', provider=provider)
    return await client.authorize_redirect(request, redirect_uri)

@router.get("/callback/{provider}")
async def oauth_callback(
    provider: str, 
    request: Request, 
    db: Session = Depends(deps.get_db)
):
    """Handle OAuth callback and create/login user."""
    if provider not in ['google', 'github']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported OAuth provider"
        )
    
    client = getattr(oauth, provider, None)
    if not client:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"OAuth provider {provider} not configured"
        )
    
    try:
        # Get access token
        token = await client.authorize_access_token(request)
        
        # Get user info from provider
        user_info = await get_oauth_user_info(provider, token, request)
        
        # Check if user exists
        user = crud.user.get_by_email(db, email=user_info['email'])
        
        if not user:
            # Create new user
            user_create = schemas.UserCreate(
                email=user_info['email'],
                full_name=user_info['name'],
                is_active=True,
                oauth_provider=user_info['provider'],
                oauth_provider_id=user_info['provider_id'],
            )
            user = crud.user.create(db, obj_in=user_create)
        else:
            # Update OAuth info if not set
            if not user.oauth_provider:
                user.oauth_provider = user_info['provider']
                user.oauth_provider_id = user_info['provider_id']
                db.commit()
        
        # Generate access token
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = security.create_access_token(
            user.id, expires_delta=access_token_expires
        )
        
        # Redirect to frontend with token
        frontend_url = f"http://localhost:3000/auth/callback?token={access_token}"
        return RedirectResponse(url=frontend_url)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"OAuth authentication failed: {str(e)}"
        )