"""
Module 10 — Event Feedback
On-the-spot feedback for workshops, seminars, FDPs, guest lectures.
Supports QR code generation for instant mobile scan (no email required).
Anonymous public submission supported.
"""
from typing import Optional

from fastapi import APIRouter, Query, Request, status

from app.core.config import settings
from app.core.dependencies import CurrentUser, FacultyUser
from app.core.exceptions import ValidationError
from app.models.feedback_template import FeedbackType
from app.schemas.campaign import CampaignCreate, DistributeRequest
from app.services import campaign_service

router = APIRouter(prefix="/event-feedback", tags=["Event Feedback"])
_FEEDBACK_TYPE = FeedbackType.EVENT_FEEDBACK


@router.get("/campaigns", status_code=status.HTTP_200_OK)
async def list_event_campaigns(
    current_user: CurrentUser,
    academic_year: Optional[str] = None,
    event_id: Optional[str] = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
):
    items, total = await campaign_service.list_campaigns(
        current_user=current_user,
        feedback_type=_FEEDBACK_TYPE,
        academic_year=academic_year,
        page=page,
        per_page=per_page,
    )
    if event_id:
        items = [c for c in items if c.event_id == event_id]
        total = len(items)
    return {
        "success": True,
        "data": [_to_dict(c) for c in items],
        "meta": {"page": page, "per_page": per_page, "total": total},
    }


@router.post("/campaigns", status_code=status.HTTP_201_CREATED)
async def create_event_campaign(current_user: FacultyUser, body: CampaignCreate):
    body = body.model_copy(update={
        "feedback_type": _FEEDBACK_TYPE,
        "settings": {
            **body.settings,
            "allow_anonymous": True,    # Event feedback is typically anonymous
            "one_time_submission": False, # Allow re-submission at events (by IP rate limit)
            "enable_reminders": False,
        },
    })
    campaign = await campaign_service.create_campaign(body, current_user)

    # Auto-publish event campaigns (no distribution delay)
    from app.models.feedback_campaign import CampaignStatus
    from datetime import datetime
    if campaign.status == CampaignStatus.DRAFT:
        campaign.status = CampaignStatus.ACTIVE
        campaign.actual_start = datetime.utcnow()
        await campaign.save()

    return {
        "success": True,
        "message": "Event feedback campaign created and activated",
        "data": _to_dict(campaign),
    }


@router.get("/campaigns/{campaign_id}", status_code=status.HTTP_200_OK)
async def get_event_campaign(campaign_id: str, current_user: CurrentUser):
    campaign = await campaign_service.get_campaign(campaign_id)
    return {"success": True, "data": _to_dict(campaign, include_sections=True)}


@router.get("/campaigns/{campaign_id}/qr", status_code=status.HTTP_200_OK)
async def get_event_qr_code(
    campaign_id: str,
    current_user: FacultyUser,
    size: int = Query(10, ge=5, le=20),
):
    """
    Generate a QR code for on-the-spot event feedback.
    For events, we use a single public campaign link (not per-token).
    """
    campaign = await campaign_service.get_campaign(campaign_id)
    feedback_url = f"{settings.FRONTEND_URL}/event/{campaign_id}"

    from app.utils.qr_generator import generate_qr_base64, generate_qr_svg
    qr_b64 = generate_qr_base64(feedback_url, box_size=size)
    qr_svg = generate_qr_svg(feedback_url)

    return {
        "success": True,
        "data": {
            "campaign_id": campaign_id,
            "campaign_title": campaign.title,
            "feedback_url": feedback_url,
            "qr_png_base64": qr_b64,
            "qr_svg": qr_svg,
            "instructions": "Display this QR code at the event venue for participants to scan.",
        },
    }


@router.post("/campaigns/{campaign_id}/distribute", status_code=status.HTTP_200_OK)
async def distribute_event_campaign(
    campaign_id: str, current_user: FacultyUser, body: DistributeRequest
):
    result = await campaign_service.distribute_campaign(
        campaign_id=campaign_id, current_user=current_user,
        send_email=body.send_email,
    )
    return {"success": True, "data": result}


@router.post("/campaigns/{campaign_id}/submit-public", status_code=status.HTTP_200_OK)
async def submit_event_feedback_public(
    campaign_id: str,
    request: Request,
    body: dict,
):
    """
    Anonymous public submission for event feedback (no token required).
    Rate-limited by IP: one submission per IP per campaign per 15 minutes.
    """
    from app.models.feedback_campaign import FeedbackCampaign, CampaignStatus
    from app.models.feedback_response import FeedbackResponse, ResponseStatus
    from app.core.redis_client import get_redis
    from bson import ObjectId
    from datetime import datetime

    campaign = await FeedbackCampaign.get(ObjectId(campaign_id))
    if not campaign or campaign.status != CampaignStatus.ACTIVE:
        return {"success": False, "message": "This feedback is not currently active"}

    # IP-based rate limiting for anonymous event feedback
    ip = _get_ip(request)
    r = get_redis()
    rate_key = f"event_fb:{campaign_id}:{ip}"
    existing = await r.get(rate_key)
    if existing:
        return {"success": False, "message": "You have already submitted feedback recently. Please wait before submitting again."}

    await r.setex(rate_key, 900, "1")  # 15-minute cooldown

    answers = body.get("answers", [])
    response = FeedbackResponse(
        campaign_id=campaign_id,
        token_id="anonymous",
        institution_id=campaign.institution_id,
        respondent_type="event_participant",
        is_anonymous=True,
        submitted_at=datetime.utcnow(),
        submission_ip=ip,
        answers=answers,
        status=ResponseStatus.COMPLETE,
    )
    await response.insert()

    # Update stats
    campaign.stats["total_responses"] = (campaign.stats.get("total_responses", 0) + 1)
    campaign.stats["last_response_at"] = datetime.utcnow().isoformat()
    await campaign.save()

    return {"success": True, "message": "Thank you for your feedback!"}


@router.get("/events/{event_id}/analytics", status_code=status.HTTP_200_OK)
async def get_event_analytics(event_id: str, current_user: FacultyUser):
    from app.models.feedback_campaign import FeedbackCampaign
    from app.analytics.aggregation_pipelines import question_analytics_pipeline
    from app.models.feedback_response import FeedbackResponse

    campaigns = await FeedbackCampaign.find(
        {"event_id": event_id, "is_deleted": False}
    ).to_list()

    results = []
    for c in campaigns:
        analytics = await FeedbackResponse.aggregate(
            question_analytics_pipeline(str(c.id))
        ).to_list()
        results.append({
            "campaign_id": str(c.id),
            "title": c.title,
            "stats": c.stats,
            "analytics": analytics,
        })
    return {"success": True, "data": results}


def _get_ip(request: Request) -> str:
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def _to_dict(c, include_sections: bool = False) -> dict:
    d = {
        "id": str(c.id), "title": c.title, "feedback_type": c.feedback_type,
        "event_id": c.event_id, "academic_year": c.academic_year,
        "status": c.status, "stats": c.stats,
        "settings": c.settings, "created_at": c.created_at.isoformat(),
        "close_date": c.close_date.isoformat() if c.close_date else None,
    }
    if include_sections:
        d["resolved_sections"] = c.resolved_sections
    return d
