from typing import Optional

from fastapi import APIRouter, Query, status

from app.core.dependencies import CurrentUser, FacultyUser
from app.models.feedback_campaign import CampaignStatus
from app.models.feedback_template import FeedbackType
from app.schemas.campaign import (
    AddRespondentsRequest,
    CampaignCreate,
    CampaignUpdate,
    DistributeRequest,
    ReminderRequest,
)
from app.services import campaign_service, response_service
from app.services.token_service import create_tokens_bulk
from app.utils.pagination import build_meta

router = APIRouter(prefix="/campaigns", tags=["Campaigns"])


@router.get("", status_code=status.HTTP_200_OK)
async def list_campaigns(
    current_user: CurrentUser,
    feedback_type: Optional[FeedbackType] = None,
    status: Optional[CampaignStatus] = None,
    academic_year: Optional[str] = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
):
    items, total = await campaign_service.list_campaigns(
        current_user=current_user,
        feedback_type=feedback_type,
        status=status,
        academic_year=academic_year,
        page=page,
        per_page=per_page,
    )
    return {
        "success": True,
        "data": [_campaign_to_dict(c) for c in items],
        "meta": build_meta(page, per_page, total),
    }


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_campaign(current_user: FacultyUser, body: CampaignCreate):
    campaign = await campaign_service.create_campaign(body, current_user)
    return {"success": True, "message": "Campaign created", "data": _campaign_to_dict(campaign)}


@router.get("/{campaign_id}", status_code=status.HTTP_200_OK)
async def get_campaign(campaign_id: str, current_user: CurrentUser):
    campaign = await campaign_service.get_campaign(campaign_id)
    return {"success": True, "data": _campaign_to_dict(campaign, include_sections=True)}


@router.put("/{campaign_id}", status_code=status.HTTP_200_OK)
async def update_campaign(
    campaign_id: str,
    current_user: CurrentUser,
    body: CampaignUpdate,
):
    campaign = await campaign_service.update_campaign(campaign_id, body, current_user)
    return {"success": True, "message": "Campaign updated", "data": _campaign_to_dict(campaign)}


@router.delete("/{campaign_id}", status_code=status.HTTP_200_OK)
async def delete_campaign(campaign_id: str, current_user: CurrentUser):
    from app.core.exceptions import ValidationError
    campaign = await campaign_service.get_campaign(campaign_id)
    if campaign.status not in (CampaignStatus.DRAFT,):
        raise ValidationError("Only draft campaigns can be deleted")
    campaign.is_deleted = True
    from datetime import datetime
    campaign.updated_at = datetime.utcnow()
    await campaign.save()
    return {"success": True, "message": "Campaign deleted"}


@router.post("/{campaign_id}/publish", status_code=status.HTTP_200_OK)
async def publish_campaign(campaign_id: str, current_user: CurrentUser):
    campaign = await campaign_service.publish_campaign(campaign_id, current_user)
    return {"success": True, "message": "Campaign published and activated", "data": _campaign_to_dict(campaign)}


@router.post("/{campaign_id}/pause", status_code=status.HTTP_200_OK)
async def pause_campaign(campaign_id: str, current_user: CurrentUser):
    campaign = await campaign_service.pause_campaign(campaign_id, current_user)
    return {"success": True, "message": "Campaign paused", "data": _campaign_to_dict(campaign)}


@router.post("/{campaign_id}/resume", status_code=status.HTTP_200_OK)
async def resume_campaign(campaign_id: str, current_user: CurrentUser):
    campaign = await campaign_service.resume_campaign(campaign_id, current_user)
    return {"success": True, "message": "Campaign resumed", "data": _campaign_to_dict(campaign)}


@router.post("/{campaign_id}/close", status_code=status.HTTP_200_OK)
async def close_campaign(campaign_id: str, current_user: CurrentUser):
    campaign = await campaign_service.close_campaign(campaign_id, current_user)
    return {"success": True, "message": "Campaign closed", "data": _campaign_to_dict(campaign)}


@router.post("/{campaign_id}/distribute", status_code=status.HTTP_200_OK)
async def distribute_campaign(
    campaign_id: str,
    current_user: CurrentUser,
    body: DistributeRequest,
):
    result = await campaign_service.distribute_campaign(
        campaign_id=campaign_id,
        current_user=current_user,
        send_email=body.send_email,
        custom_subject=body.custom_subject,
        custom_message=body.custom_message,
    )
    return {"success": True, "message": "Distribution queued", "data": result}


@router.get("/{campaign_id}/stats", status_code=status.HTTP_200_OK)
async def get_campaign_stats(campaign_id: str, current_user: CurrentUser):
    stats = await campaign_service.get_campaign_stats(campaign_id)
    return {"success": True, "data": stats}


@router.get("/{campaign_id}/tokens", status_code=status.HTTP_200_OK)
async def list_campaign_tokens(
    campaign_id: str,
    current_user: CurrentUser,
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=200),
    token_status: Optional[str] = None,
):
    from app.models.feedback_token import FeedbackToken

    query: dict = {"campaign_id": campaign_id}
    if token_status:
        query["status"] = token_status

    skip = (page - 1) * per_page
    total = await FeedbackToken.find(query).count()
    tokens = await FeedbackToken.find(query).skip(skip).limit(per_page).to_list()

    return {
        "success": True,
        "data": [
            {
                "id": str(t.id),
                "respondent_name": t.respondent_name,
                "respondent_email": t.respondent_email,
                "respondent_type": t.respondent_type,
                "status": t.status,
                "email_sent_at": t.email_sent_at.isoformat() if t.email_sent_at else None,
                "submitted_at": t.submitted_at.isoformat() if t.submitted_at else None,
                "expires_at": t.expires_at.isoformat(),
            }
            for t in tokens
        ],
        "meta": build_meta(page, per_page, total),
    }


@router.post("/{campaign_id}/respondents", status_code=status.HTTP_200_OK)
async def add_respondents(
    campaign_id: str,
    current_user: CurrentUser,
    body: AddRespondentsRequest,
):
    result = await campaign_service.add_manual_respondents(
        campaign_id, body.respondents, current_user
    )
    return {"success": True, "message": f"Added {result['added']} respondent(s)", "data": result}


@router.post("/{campaign_id}/remind", status_code=status.HTTP_200_OK)
async def send_reminders(
    campaign_id: str,
    current_user: CurrentUser,
    body: ReminderRequest,
):
    from app.models.feedback_token import FeedbackToken, TokenStatus
    from app.models.email_campaign import EmailCampaign, EmailCampaignType
    from app.services.email_service import render_reminder_email
    from app.workers.email_tasks import send_feedback_emails

    campaign = await campaign_service.get_campaign(campaign_id)

    pending_count = await FeedbackToken.find(
        {"campaign_id": campaign_id, "status": {"$in": [TokenStatus.PENDING, TokenStatus.SENT, TokenStatus.OPENED]}}
    ).count()

    if pending_count == 0:
        return {"success": True, "message": "No pending respondents to remind", "data": {"queued": 0}}

    subject, body_html = render_reminder_email(
        campaign_title=campaign.title,
        institution_name=campaign.institution_id,
        reminder_number=1,
        custom_message=body.custom_message,
    )
    if body.custom_subject:
        subject = body.custom_subject

    email_camp = EmailCampaign(
        feedback_campaign_id=campaign_id,
        institution_id=campaign.institution_id,
        type=EmailCampaignType.REMINDER_1,
        subject=subject,
        body_html=body_html,
        total_recipients=pending_count,
    )
    await email_camp.insert()
    send_feedback_emails.delay(campaign_id, str(email_camp.id))

    return {"success": True, "message": f"Reminder queued for {pending_count} respondents", "data": {"queued": pending_count}}


@router.get("/{campaign_id}/responses", status_code=status.HTTP_200_OK)
async def get_campaign_responses(
    campaign_id: str,
    current_user: CurrentUser,
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=200),
):
    items, total = await response_service.get_campaign_responses(campaign_id, page, per_page)
    return {
        "success": True,
        "data": [
            {
                "id": str(r.id),
                "respondent_type": r.respondent_type,
                "is_anonymous": r.is_anonymous,
                "submitted_at": r.submitted_at.isoformat(),
                "completion_time_seconds": r.completion_time_seconds,
                "co_scores": r.co_scores,
                "po_scores": r.po_scores,
                "status": r.status,
            }
            for r in items
        ],
        "meta": build_meta(page, per_page, total),
    }


def _campaign_to_dict(c, include_sections: bool = False) -> dict:
    data = {
        "id": str(c.id),
        "title": c.title,
        "description": c.description,
        "feedback_type": c.feedback_type,
        "template_id": c.template_id,
        "academic_year": c.academic_year,
        "semester": c.semester,
        "subject_id": c.subject_id,
        "program_id": c.program_id,
        "event_id": c.event_id,
        "status": c.status,
        "distribution_status": c.distribution_status,
        "stats": c.stats,
        "respondent_config": c.respondent_config,
        "settings": c.settings,
        "notification_config": c.notification_config,
        "scheduled_start": c.scheduled_start.isoformat() if c.scheduled_start else None,
        "actual_start": c.actual_start.isoformat() if c.actual_start else None,
        "close_date": c.close_date.isoformat() if c.close_date else None,
        "created_by": c.created_by,
        "created_at": c.created_at.isoformat(),
        "updated_at": c.updated_at.isoformat(),
    }
    if include_sections:
        data["resolved_sections"] = c.resolved_sections
    return data
