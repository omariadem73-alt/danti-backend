"""Email notifications (voicemail summaries, booking confirmations) via SMTP."""

import logging
import smtplib
from email.message import EmailMessage

from config import get_settings

logger = logging.getLogger(__name__)


def send_email(to: str, subject: str, body: str) -> bool:
    """Send a plain-text email. Returns False (and logs) when SMTP is not
    configured, so callers never crash the webhook flow."""
    settings = get_settings()
    if not settings.smtp_host or not settings.smtp_user:
        logger.warning("SMTP non configuré — email non envoyé (sujet : %s)", subject)
        return False

    message = EmailMessage()
    message["From"] = settings.smtp_user
    message["To"] = to
    message["Subject"] = subject
    message.set_content(body)

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as smtp:
        smtp.starttls()
        smtp.login(settings.smtp_user, settings.smtp_password)
        smtp.send_message(message)
    return True


def send_voicemail_summary(clinic_email: str, caller_number: str, summary: str) -> bool:
    body = (
        f"Nouveau message vocal reçu par DANTI.\n\n"
        f"Numéro de l'appelant : {caller_number or 'inconnu'}\n\n"
        f"Résumé :\n{summary}\n"
    )
    return send_email(clinic_email, "DANTI — Nouveau message vocal", body)
