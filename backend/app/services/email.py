import logging
import smtplib
from email.message import EmailMessage

from app.core.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    async def send_daily_digest(self, to_email: str, subject: str, body: str) -> None:
        if not all([settings.smtp_host, settings.smtp_username, settings.smtp_password, settings.email_from]):
            logger.info("Email settings are incomplete; skipping digest to %s", to_email)
            return
        message = EmailMessage()
        message["From"] = settings.email_from
        message["To"] = to_email
        message["Subject"] = subject
        message.set_content(body)
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as smtp:
            smtp.starttls()
            smtp.login(settings.smtp_username, settings.smtp_password)
            smtp.send_message(message)


email_service = EmailService()
