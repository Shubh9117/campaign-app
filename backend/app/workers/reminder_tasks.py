import asyncio
import logging
from datetime import datetime, timedelta

from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task
def send_campaign_reminders():
    asyncio.run(_send_campaign_reminders())


@celery_app.task
def close_expired_campaigns():
    asyncio.run(_close_expired_campaigns())


async def _send_campaign_reminders():
    from app.core.database import init_db
    from app.models.feedback_campaign import FeedbackCampaign, CampaignStatus
    from app.models.feedback_token import FeedbackToken, TokenStatus

    await init_db()

    now = datetime.utcnow()
    active_campaigns = await FeedbackCampaign.find(
        {"status": CampaignStatus.ACTIVE, "is_deleted": False}
    ).to_list()

    for campaign in active_campaigns:
        if not campaign.settings.get("enable_reminders", True):
            continue

        reminder_days = campaign.settings.get("reminder_days", [3, 7, 14])
        reminders_sent = campaign.notification_config.get("reminders_sent", [])

        if not campaign.actual_start:
            continue

        days_since_start = (now - campaign.actual_start).days

        for reminder_day in reminder_days:
            if reminder_day in reminders_sent:
                continue
            if days_since_start >= reminder_day:
                pending_tokens = await FeedbackToken.find(
                    {"campaign_id": str(campaign.id), "status": TokenStatus.PENDING}
                ).to_list()

                if pending_tokens:
                    logger.info(
                        f"Sending reminder {reminder_day} for campaign {campaign.id}, "
                        f"{len(pending_tokens)} pending"
                    )
                    # Queue email task
                    from app.workers.email_tasks import send_feedback_emails

                    reminders_sent.append(reminder_day)
                    campaign.notification_config["reminders_sent"] = reminders_sent
                    campaign.notification_config["last_reminder_at"] = now.isoformat()
                    await campaign.save()
                break


async def _close_expired_campaigns():
    from app.core.database import init_db
    from app.models.feedback_campaign import FeedbackCampaign, CampaignStatus

    await init_db()

    now = datetime.utcnow()
    expired = await FeedbackCampaign.find(
        {
            "status": CampaignStatus.ACTIVE,
            "close_date": {"$lte": now},
            "is_deleted": False,
        }
    ).to_list()

    for campaign in expired:
        campaign.status = CampaignStatus.CLOSED
        campaign.actual_close = now
        await campaign.save()
        logger.info(f"Auto-closed campaign: {campaign.id}")
