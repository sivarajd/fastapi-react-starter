from datetime import timedelta
from typing import Any

from fastapi import APIRouter, Body, Depends, HTTPException, status, BackgroundTasks
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.api import deps
from app.core import security, totp
from app.core.config import settings
from app.core.rate_limiter import rate_limit
from app.tasks import send_reset_password_email_task, send_new_account_email_task

router = APIRouter()

@router.post("/login", response_model=schemas.Token)
def login(
    db: Session = Depends(deps.get_db),
    form_data: OAuth2PasswordRequestForm = Depends(),
) -> Any:
    """
    OAuth2 compatible token login, get an access token for future requests.
    """
    user = crud.user.authenticate(
        db, email=form_data.username, password=form_data.password
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user",
        )
    
    # Check if MFA is enabled
    if user.mfa_enabled:
        return {
            "access_token": "",
            "token_type": "bearer",
            "mfa_required": True,
            "user_id": str(user.id),
        }
    
    # No MFA, generate token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return {
        "access_token": security.create_access_token(
            user.id, expires_delta=access_token_expires
        ),
        "token_type": "bearer",
        "mfa_required": False,
        "refresh_token": security.create_refresh_token(user.id),
    }

@router.post("/login/mfa", response_model=schemas.Token)
def login_mfa(
    *,
    db: Session = Depends(deps.get_db),
    mfa_data: schemas.MFALogin,
) -> Any:
    """
    Second step for MFA login.
    """
    user = crud.user.get(db, id=mfa_data.user_id)
    if not user or not user.is_active or not user.mfa_enabled or not user.mfa_secret:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid MFA request",
        )
    
    # Verify TOTP
    if not totp.verify_totp(user.mfa_secret, mfa_data.totp_code):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid TOTP code",
        )
    
    # Generate token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return {
        "access_token": security.create_access_token(
            user.id, expires_delta=access_token_expires
        ),
        "token_type": "bearer",
        "mfa_required": False,
        "refresh_token": security.create_refresh_token(user.id),
    }

@router.post("/signup", response_model=schemas.User)
def create_user(
    *,
    db: Session = Depends(deps.get_db),
    user_in: schemas.UserCreate,
    background_tasks: BackgroundTasks,
    _: None = Depends(rate_limit(times=5, seconds=300))  # 5 signups per 5 minutes
) -> Any:
    """
    Create new user.
    """
    user = crud.user.get_by_email(db, email=user_in.email)
    if user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )
    
    # Default role is patient unless specified otherwise
    if not hasattr(user_in, "role") or not user_in.role:
        user_in.role = "patient"
    
    user = crud.user.create(db, obj_in=user_in)
    
    # Send welcome email in background
    background_tasks.add_task(
        send_new_account_email_task.delay,
        user.email, user.full_name or user.email, "Welcome!"
    )
    
    return user

@router.post("/mfa/setup", response_model=schemas.MFASetup)
def setup_mfa(
    *,
    db: Session = Depends(deps.get_db),
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Setup MFA for the current user.
    """
    # Generate new TOTP secret
    secret = totp.generate_totp_secret()
    
    # Get TOTP URI for QR code
    uri = totp.get_totp_uri(secret, current_user.email)
    
    # Store secret temporarily (will be confirmed in the next step)
    current_user.mfa_secret = secret
    db.commit()
    
    return {
        "secret": secret,
        "uri": uri,
    }

@router.post("/mfa/confirm", response_model=schemas.Msg)
def confirm_mfa(
    *,
    db: Session = Depends(deps.get_db),
    mfa_confirm: schemas.MFAConfirm,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Confirm MFA setup.
    """
    if not current_user.mfa_secret:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="MFA not set up",
        )
    
    # Verify TOTP
    if not totp.verify_totp(current_user.mfa_secret, mfa_confirm.totp_code):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid TOTP code",
        )
    
    # Enable MFA
    current_user.mfa_enabled = True
    db.commit()
    
    return {"msg": "MFA enabled successfully"}

@router.post("/mfa/disable", response_model=schemas.Msg)
def disable_mfa(
    *,
    db: Session = Depends(deps.get_db),
    mfa_disable: schemas.MFADisable,
    current_user: models.User = Depends(deps.get_current_user),
) -> Any:
    """
    Disable MFA.
    """
    if not current_user.mfa_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="MFA not enabled",
        )
    
    # Verify password
    if not security.verify_password(mfa_disable.password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid password",
        )
    
    # Disable MFA
    current_user.mfa_enabled = False
    current_user.mfa_secret = None
    db.commit()
    
    return {"msg": "MFA disabled successfully"}

@router.post("/password-recovery/{email}", response_model=schemas.Msg)
def recover_password(
    email: str, 
    background_tasks: BackgroundTasks,
    db: Session = Depends(deps.get_db),
) -> Any:
    """
    Password Recovery.
    """
    user = crud.user.get_by_email(db, email=email)
    if not user:
        # Don't reveal that the user doesn't exist
        return {"msg": "Password recovery email sent"}
    
    # Generate password reset token
    password_reset_token = security.generate_password_reset_token(email)
    
    # Send email with token in background
    background_tasks.add_task(
        send_reset_password_email_task.delay,
        email, email, password_reset_token
    )
    
    return {"msg": "Password recovery email sent"}

@router.post("/reset-password", response_model=schemas.Msg)
def reset_password(
    *,
    db: Session = Depends(deps.get_db),
    token: str = Body(...),
    new_password: str = Body(...),
) -> Any:
    """
    Reset password.
    """
    email = security.verify_password_reset_token(token)
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid token",
        )
    
    user = crud.user.get_by_email(db, email=email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    # Update password
    hashed_password = security.get_password_hash(new_password)
    user.hashed_password = hashed_password
    db.commit()
    
    return {"msg": "Password updated successfully"}

@router.post("/refresh", response_model=schemas.Token)
def refresh_token(
    *,
    db: Session = Depends(deps.get_db),
    refresh_token: str = Body(...),
) -> Any:
    """
    Refresh access token.
    """
    user_id = security.verify_refresh_token(refresh_token)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )
    
    user = crud.user.get(db, id=user_id)
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user",
        )
    
    # Generate new access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = security.create_access_token(
        user.id, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "mfa_required": False,
    }