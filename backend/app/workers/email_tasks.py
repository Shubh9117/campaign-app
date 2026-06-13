import asyncio
import logging
from typing import Optional

from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def send_feedback_emails(self, campaign_id: str, email_campaign_id: str):
    try:
        asyncio.run(_send_feedback_emails(campaign_id, email_campaign_id))
    except Exception as exc:
        logger.error(f"Email task failed: {exc}", exc_info=True)
        raise self.retry(exc=exc)


async def _send_feedback_emails(campaign_id: str, email_campaign_id: str):
    import motor.motor_asyncio
    from beanie import init_beanie

    from app.core.config import settings
    from app.core.database import get_client, init_db
    from app.models.email_campaign import EmailCampaign, EmailCampaignStatus
    from app.models.feedback_campaign import FeedbackCampaign
    from app.models.feedback_token import FeedbackToken, TokenStatus
    from app.models.email_log import EmailLog, EmailStatus
    from bson import ObjectId
    from datetime import datetime

    await init_db()

    email_campaign = await EmailCampaign.get(ObjectId(email_campaign_id))
    if not email_campaign:
        return

    email_campaign.status = EmailCampaignStatus.IN_PROGRESS
    email_campaign.started_at = datetime.utcnow()
    await email_campaign.save()

    tokens = await FeedbackToken.find(
        {"campaign_id": campaign_id, "status": TokenStatus.PENDING}
    ).to_list()

    sent_count = 0
    failed_count = 0

    for token in tokens:
        try:
            feedback_url = f"{settings.feedback_public_url}/{token.token}"
            await _send_single_email(
                to_email=token.respondent_email,
                to_name=token.respondent_name,
                subject=email_campaign.subject,
                body_html=email_campaign.body_html.replace("{{FEEDBACK_URL}}", feedback_url),
            )
            token.status = TokenStatus.SENT
            token.email_sent_at = datetime.utcnow()
            await token.save()

            log = EmailLog(
                email_campaign_id=email_campaign_id,
                feedback_token_id=str(token.id),
                institution_id=token.institution_id,
                recipient_email=token.respondent_email,
                recipient_name=token.respondent_name,
                status=EmailStatus.SENT,
                sent_at=datetime.utcnow(),
            )
            await log.insert()
            sent_count += 1
        except Exception as e:
            logger.error(f"Failed to send email to {token.respondent_email}: {e}")
            failed_count += 1

    email_campaign.sent = sent_count
    email_campaign.failed = failed_count
    email_campaign.status = EmailCampaignStatus.COMPLETED
    email_campaign.completed_at = datetime.utcnow()
    await email_campaign.save()


async def _send_single_email(to_email: str, to_name: str, subject: str, body_html: str):
    import smtplib
    from email.mime.multipart import MIMEMultipart
    from email.mime.text import MIMEText

    from app.core.config import settings

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"{settings.EMAIL_FROM_NAME} <{settings.EMAIL_FROM}>"
    msg["To"] = f"{to_name} <{to_email}>"

    html_part = MIMEText(body_html, "html")
    msg.attach(html_part)

    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
        if settings.SMTP_USE_TLS:
            server.starttls()
        if settings.SMTP_USERNAME:
            server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
        server.sendmail(settings.EMAIL_FROM, to_email, msg.as_string())
