import emails
from emails.template import JinjaTemplate
from typing import Any, Dict, Optional
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

def send_email(
    email_to: str,
    subject_template: str = "",
    html_template: str = "",
    environment: Dict[str, Any] = None,
) -> None:
    """Send email using the configured SMTP settings."""
    if not settings.EMAILS_FROM_EMAIL:
        logger.warning("Email sending disabled - no EMAILS_FROM_EMAIL configured")
        return
    
    if not all([settings.SMTP_HOST, settings.SMTP_USER, settings.SMTP_PASSWORD]):
        logger.warning("Email sending disabled - SMTP settings not configured")
        return
    
    message = emails.html(
        html=JinjaTemplate(html_template),
        subject=JinjaTemplate(subject_template),
        mail_from=(settings.EMAILS_FROM_NAME, settings.EMAILS_FROM_EMAIL),
    )
    
    smtp_options = {
        "host": settings.SMTP_HOST,
        "port": settings.SMTP_PORT or (587 if settings.SMTP_TLS else 25),
        "tls": settings.SMTP_TLS,
        "user": settings.SMTP_USER,
        "password": settings.SMTP_PASSWORD,
    }
    
    try:
        response = message.send(to=email_to, render=environment, smtp=smtp_options)
        logger.info(f"Email sent successfully to {email_to}")
    except Exception as e:
        logger.error(f"Failed to send email to {email_to}: {str(e)}")
        raise

def send_reset_password_email(email_to: str, email: str, token: str) -> None:
    """Send password reset email."""
    project_name = settings.PROJECT_NAME
    subject = f"{project_name} - Password recovery for user {email}"
    
    # Simple HTML template - in production, use proper templates
    html_content = f"""
    <html>
    <body>
        <h2>Password Recovery</h2>
        <p>Hello,</p>
        <p>You have requested to reset your password. Click the link below to reset it:</p>
        <p><a href="http://localhost:3000/reset-password?token={token}">Reset Password</a></p>
        <p>If you didn't request this, please ignore this email.</p>
        <p>Best regards,<br>{project_name} Team</p>
    </body>
    </html>
    """
    
    send_email(
        email_to=email_to,
        subject_template=subject,
        html_template=html_content,
    )

def send_new_account_email(email_to: str, username: str, password: str) -> None:
    """Send new account email."""
    project_name = settings.PROJECT_NAME
    subject = f"{project_name} - New account for user {username}"
    
    html_content = f"""
    <html>
    <body>
        <h2>Welcome to {project_name}!</h2>
        <p>Hello {username},</p>
        <p>Your account has been created successfully.</p>
        <p>You can now login with your email and password.</p>
        <p>Best regards,<br>{project_name} Team</p>
    </body>
    </html>
    """
    
    send_email(
        email_to=email_to,
        subject_template=subject,
        html_template=html_content,
    )