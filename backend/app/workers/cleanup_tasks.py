import asyncio
import logging
from datetime import datetime

from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task
def cleanup_expired_tokens():
    asyncio.run(_cleanup_expired_tokens())


async def _cleanup_expired_tokens():
    from app.core.database import init_db
    from app.models.feedback_token import FeedbackToken, TokenStatus

    await init_db()

    now = datetime.utcnow()
    result = await FeedbackToken.find(
        {
            "status": {"$in": [TokenStatus.PENDING, TokenStatus.SENT]},
            "expires_at": {"$lte": now},
        }
    ).update({"$set": {"status": TokenStatus.EXPIRED}})

    logger.info(f"Expired tokens updated")
