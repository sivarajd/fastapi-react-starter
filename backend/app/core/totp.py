import base64
import os
from typing import Tuple

import pyotp

def generate_totp_secret() -> str:
    """
    Generate a new TOTP secret.
    """
    return pyotp.random_base32()

def get_totp_uri(secret: str, email: str) -> str:
    """
    Get the TOTP URI for QR code generation.
    """
    return pyotp.totp.TOTP(secret).provisioning_uri(
        name=email, issuer_name="MyApp"
    )

def verify_totp(secret: str, token: str) -> bool:
    """
    Verify a TOTP token.
    """
    totp = pyotp.TOTP(secret)
    return totp.verify(token)