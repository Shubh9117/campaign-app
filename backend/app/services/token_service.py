import uuid
from datetime import datetime, timedelta
from typing import Optional

import structlog

from app.core.config import settings
from app.core.exceptions import (
    FeedbackCampaignClosedError,
    FeedbackTokenInvalidError,
    FeedbackTokenUsedError,
)
from app.models.feedback_campaign import CampaignStatus, FeedbackCampaign
from app.models.feedback_token import FeedbackToken, TokenStatus

logger = structlog.get_logger()


def _generate_token() -> str:
    return str(uuid.uuid4())


def _get_expiry(respondent_type: str) -> datetime:
    type_lower = respondent_type.lower()
    if type_lower == "alumni":
        days = settings.TOKEN_EXPIRY_DAYS_ALUMNI
    elif type_lower in ("recruiter", "parent", "external"):
        days = settings.TOKEN_EXPIRY_DAYS_EXTERNAL
    else:
        days = settings.TOKEN_EXPIRY_DAYS_STUDENT
    return datetime.utcnow() + timedelta(days=days)


async def create_token(
    campaign_id: str,
    institution_id: str,
    respondent_email: str,
    respondent_name: str,
    respondent_type: str,
    respondent_id: Optional[str] = None,
) -> FeedbackToken:
    existing = await FeedbackToken.find_one(
        {
            "campaign_id": campaign_id,
            "respondent_email": respondent_email,
        }
    )
    if existing:
        return existing

    token_str = _generate_token()
    # Guarantee uniqueness (extremely unlikely collision but safe)
    while await FeedbackToken.find_one({"token": token_str}):
        token_str = _generate_token()

    token = FeedbackToken(
        campaign_id=campaign_id,
        institution_id=institution_id,
        token=token_str,
        respondent_id=respondent_id,
        respondent_type=respondent_type,
        respondent_name=respondent_name,
        respondent_email=respondent_email,
        expires_at=_get_expiry(respondent_type),
    )
    await token.insert()
    return token


async def create_tokens_bulk(
    campaign: FeedbackCampaign,
    respondents: list[dict],
) -> list[FeedbackToken]:
    tokens = []
    for r in respondents:
        token = await create_token(
            campaign_id=str(campaign.id),
            institution_id=campaign.institution_id,
            respondent_email=r["email"],
            respondent_name=r["name"],
            respondent_type=r.get("type", campaign.respondent_config.get("type", "student")),
            respondent_id=r.get("respondent_id"),
        )
        tokens.append(token)
    logger.info("tokens_created", campaign_id=str(campaign.id), count=len(tokens))
    return tokens


async def validate_token(token_str: str) -> tuple[FeedbackToken, FeedbackCampaign]:
    token = await FeedbackToken.find_one({"token": token_str})
    if not token:
        raise FeedbackTokenInvalidError()

    if token.status == TokenStatus.SUBMITTED:
        raise FeedbackTokenUsedError()

    if token.status == TokenStatus.EXPIRED or datetime.utcnow() > token.expires_at:
        if token.status != TokenStatus.EXPIRED:
            token.status = TokenStatus.EXPIRED
            await token.save()
        raise FeedbackTokenInvalidError()

    from bson import ObjectId
    campaign = await FeedbackCampaign.get(ObjectId(token.campaign_id))
    if not campaign or campaign.is_deleted:
        raise FeedbackTokenInvalidError()

    if campaign.status == CampaignStatus.CLOSED:
        raise FeedbackCampaignClosedError()

    if campaign.status not in (CampaignStatus.ACTIVE, CampaignStatus.PAUSED):
        raise FeedbackCampaignClosedError()

    return token, campaign


async def mark_token_opened(token: FeedbackToken) -> None:
    if not token.form_first_opened_at:
        token.form_first_opened_at = datetime.utcnow()
        if token.status == TokenStatus.SENT:
            token.status = TokenStatus.OPENED
        token.updated_at = datetime.utcnow()
        await token.save()


async def mark_token_submitted(
    token: FeedbackToken,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> None:
    token.status = TokenStatus.SUBMITTED
    token.submitted_at = datetime.utcnow()
    token.submission_ip = ip_address
    token.user_agent = user_agent
    token.updated_at = datetime.utcnow()
    await token.save()
