from typing import Optional
from pydantic import BaseModel, EmailStr

class Token(BaseModel):
    access_token: str
    token_type: str
    mfa_required: bool = False
    user_id: Optional[str] = None
    refresh_token: Optional[str] = None

class TokenPayload(BaseModel):
    sub: Optional[str] = None
    exp: Optional[int] = None

class MFALogin(BaseModel):
    user_id: str
    totp_code: str

class MFASetup(BaseModel):
    secret: str
    uri: str

class MFAConfirm(BaseModel):
    totp_code: str

class MFADisable(BaseModel):
    password: str

class Msg(BaseModel):
    msg: str