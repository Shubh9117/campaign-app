from typing import Optional

import motor.motor_asyncio
from beanie import init_beanie

from app.core.config import settings


_client: Optional[motor.motor_asyncio.AsyncIOMotorClient] = None


def get_client() -> motor.motor_asyncio.AsyncIOMotorClient:
    global _client
    if _client is None:
        _client = motor.motor_asyncio.AsyncIOMotorClient(
            settings.MONGODB_URL,
            maxPoolSize=settings.MONGODB_MAX_CONNECTIONS,
            minPoolSize=settings.MONGODB_MIN_CONNECTIONS,
            serverSelectionTimeoutMS=5000,
        )
    return _client


async def init_db() -> None:
    from app.models.user import User
    from app.models.department import Department
    from app.models.program import Program
    from app.models.subject import Subject
    from app.models.course_outcome import CourseOutcome
    from app.models.program_outcome import ProgramOutcome
    from app.models.program_specific_outcome import ProgramSpecificOutcome
    from app.models.co_po_mapping import COPOMapping
    from app.models.feedback_template import FeedbackTemplate
    from app.models.feedback_campaign import FeedbackCampaign
    from app.models.feedback_token import FeedbackToken
    from app.models.feedback_response import FeedbackResponse
    from app.models.attainment_record import AttainmentRecord
    from app.models.email_campaign import EmailCampaign
    from app.models.email_log import EmailLog
    from app.models.report_cache import ReportCache
    from app.models.ai_insights_cache import AIInsightsCache
    from app.models.audit_log import AuditLog
    from app.models.system_config import SystemConfig
    import logging

    logger = logging.getLogger(__name__)

    try:
        client = get_client()
        db = client[settings.MONGODB_DB_NAME]

        await init_beanie(
            database=db,
            document_models=[
                User, Department, Program, Subject,
                CourseOutcome, ProgramOutcome, ProgramSpecificOutcome,
                COPOMapping, FeedbackTemplate, FeedbackCampaign,
                FeedbackToken, FeedbackResponse, AttainmentRecord,
                EmailCampaign, EmailLog, ReportCache,
                AIInsightsCache, AuditLog, SystemConfig,
            ],
        )
        logger.info("MongoDB connected and Beanie initialized successfully.")
    except Exception as exc:
        logger.error(
            f"MongoDB connection failed: {exc}\n"
            "The API will start but database-dependent endpoints will return 503.\n"
            "Fix MONGODB_URL in .env and restart."
        )


async def close_db() -> None:
    global _client
    if _client:
        _client.close()
        _client = None
