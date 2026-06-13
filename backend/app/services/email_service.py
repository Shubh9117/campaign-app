import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Optional
from pathlib import Path

import structlog
from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.core.config import settings

logger = structlog.get_logger()

# Jinja2 template environment
_templates_dir = Path(__file__).parent.parent / "templates" / "email"
_jinja_env = Environment(
    loader=FileSystemLoader(str(_templates_dir)),
    autoescape=select_autoescape(["html"]),
)


def _render_template(template_name: str, **context) -> str:
    try:
        template = _jinja_env.get_template(template_name)
        return template.render(**context)
    except Exception:
        return _fallback_html(template_name, context)


def _fallback_html(template_name: str, context: dict) -> str:
    feedback_url = context.get("feedback_url", "#")
    respondent_name = context.get("respondent_name", "Respondent")
    campaign_title = context.get("campaign_title", "Feedback")
    return f"""
    <html><body>
    <p>Dear {respondent_name},</p>
    <p>You are requested to complete the <strong>{campaign_title}</strong> feedback.</p>
    <p><a href="{feedback_url}" style="background:#1565c0;color:white;padding:12px 24px;text-decoration:none;border-radius:4px;">Complete Feedback</a></p>
    <p>Link: {feedback_url}</p>
    <p>Thank you.</p>
    </body></html>
    """


def render_initial_email(
    campaign_title: str,
    institution_name: str,
    custom_subject: Optional[str] = None,
    custom_message: Optional[str] = None,
) -> tuple[str, str]:
    subject = custom_subject or f"Feedback Request: {campaign_title}"
    body_html = _render_template(
        "initial_feedback.html",
        campaign_title=campaign_title,
        institution_name=institution_name,
        custom_message=custom_message,
        feedback_url="{{FEEDBACK_URL}}",  # Replaced per-token at send time
        respondent_name="{{RESPONDENT_NAME}}",
        frontend_url=settings.FRONTEND_URL,
    )
    return subject, body_html


def render_reminder_email(
    campaign_title: str,
    institution_name: str,
    reminder_number: int,
    custom_message: Optional[str] = None,
) -> tuple[str, str]:
    subject = f"Reminder ({reminder_number}): Please complete your feedback — {campaign_title}"
    body_html = _render_template(
        "reminder_feedback.html",
        campaign_title=campaign_title,
        institution_name=institution_name,
        reminder_number=reminder_number,
        custom_message=custom_message,
        feedback_url="{{FEEDBACK_URL}}",
        respondent_name="{{RESPONDENT_NAME}}",
        frontend_url=settings.FRONTEND_URL,
    )
    return subject, body_html


def render_thank_you_email(
    campaign_title: str,
    institution_name: str,
) -> tuple[str, str]:
    subject = f"Thank you for your feedback — {campaign_title}"
    body_html = _render_template(
        "thank_you.html",
        campaign_title=campaign_title,
        institution_name=institution_name,
        frontend_url=settings.FRONTEND_URL,
        respondent_name="{{RESPONDENT_NAME}}",
    )
    return subject, body_html


async def send_email_direct(
    to_email: str,
    to_name: str,
    subject: str,
    body_html: str,
) -> bool:
    """Direct synchronous SMTP send (for low-volume or testing)."""
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = f"{settings.EMAIL_FROM_NAME} <{settings.EMAIL_FROM}>"
        msg["To"] = f"{to_name} <{to_email}>"
        msg.attach(MIMEText(body_html, "html"))

        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as server:
            if settings.SMTP_USE_TLS:
                server.starttls()
            if settings.SMTP_USERNAME:
                server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            server.sendmail(settings.EMAIL_FROM, to_email, msg.as_string())

        logger.info("email_sent_direct", to=to_email, subject=subject)
        return True
    except Exception as exc:
        logger.error("email_send_failed", to=to_email, error=str(exc))
        return False


async def test_smtp_connection() -> dict:
    """Test SMTP configuration."""
    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=5) as server:
            if settings.SMTP_USE_TLS:
                server.starttls()
            if settings.SMTP_USERNAME:
                server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
        return {"success": True, "message": "SMTP connection successful"}
    except Exception as exc:
        return {"success": False, "message": str(exc)}
