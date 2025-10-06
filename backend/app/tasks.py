from celery import current_task
from app.core.celery_app import celery_app
from app.core.email import send_reset_password_email, send_new_account_email
import logging

logger = logging.getLogger(__name__)

@celery_app.task(bind=True)
def send_reset_password_email_task(self, email_to: str, email: str, token: str):
    """Background task to send password reset email."""
    try:
        send_reset_password_email(email_to, email, token)
        logger.info(f"Password reset email sent to {email_to}, task_id: {self.request.id}")
    except Exception as e:
        logger.error(f"Failed to send password reset email to {email_to}, error: {str(e)}, task_id: {self.request.id}")
        raise

@celery_app.task(bind=True)
def send_new_account_email_task(self, email_to: str, username: str, password: str):
    """Background task to send new account email."""
    try:
        send_new_account_email(email_to, username, password)
        logger.info(f"New account email sent to {email_to}, task_id: {self.request.id}")
    except Exception as e:
        logger.error(f"Failed to send new account email to {email_to}, error: {str(e)}, task_id: {self.request.id}")
        raise

@celery_app.task(bind=True)
def example_background_task(self, message: str):
    """Example background task."""
    logger.info(f"Processing background task: {message}, task_id: {self.request.id}")
    # Simulate some work
    import time
    time.sleep(5)
    return f"Task completed: {message}"