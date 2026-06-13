"""
Module 8 — Exit Survey
Comprehensive survey for graduating batch covering program outcomes,
curriculum, infrastructure, and overall experience.
"""
from typing import Optional

from fastapi import APIRouter, Query, status

from app.core.dependencies import CurrentUser, HODUser, IQACUser
from app.core.exceptions import ValidationError
from app.models.feedback_template import FeedbackType
from app.schemas.campaign import CampaignCreate, DistributeRequest
from app.services import campaign_service
from app.services.token_service import create_tokens_bulk

router = APIRouter(prefix="/exit-survey", tags=["Exit Survey"])
_FEEDBACK_TYPE = FeedbackType.EXIT_SURVEY


@router.get("/campaigns", status_code=status.HTTP_200_OK)
async def list_exit_surveys(
    current_user: CurrentUser,
    academic_year: Optional[str] = None,
    program_id: Optional[str] = None,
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
    if program_id:
        items = [c for c in items if c.program_id == program_id]
        total = len(items)
    return {
        "success": True,
        "data": [_to_dict(c) for c in items],
        "meta": {"page": page, "per_page": per_page, "total": total},
    }


@router.post("/campaigns", status_code=status.HTTP_201_CREATED)
async def create_exit_survey(current_user: IQACUser, body: CampaignCreate):
    if not body.program_id:
        raise ValidationError("program_id is required for exit surveys")

    body = body.model_copy(update={
        "feedback_type": _FEEDBACK_TYPE,
        "settings": {
            **body.settings,
            "token_expiry_days": 30,
            "allow_anonymous": False,
            "enable_reminders": True,
            "reminder_days": [3, 7, 14],
            "min_responses_for_report": 10,
        },
    })
    campaign = await campaign_service.create_campaign(body, current_user)
    return {"success": True, "message": "Exit survey campaign created", "data": _to_dict(campaign)}


@router.post("/campaigns/{campaign_id}/distribute-to-batch", status_code=status.HTTP_200_OK)
async def distribute_to_graduating_batch(
    campaign_id: str,
    current_user: IQACUser,
    body: dict,
):
    """
    Distribute exit survey to graduating batch.
    body: {graduation_year, program_id, department_id}
    """
    campaign = await campaign_service.get_campaign(campaign_id)

    from app.models.user import User, UserRole

    query: dict = {
        "institution_id": campaign.institution_id,
        "role": UserRole.STUDENT,
        "is_active": True,
        "is_deleted": False,
    }
    if body.get("program_id"):
        query["program_id"] = body["program_id"]
    if body.get("department_id"):
        query["department_id"] = body["department_id"]

    # Filter by graduation year (stored in external_metadata)
    graduation_year = body.get("graduation_year")
    students = await User.find(query).to_list()

    if graduation_year:
        students = [
            s for s in students
            if str((s.external_metadata or {}).get("graduation_year", "")) == str(graduation_year)
        ]

    if not students:
        return {
            "success": False,
            "message": "No students found for the specified batch. Check graduation_year in student metadata.",
        }

    respondents = [
        {
            "email": s.email,
            "name": s.full_name,
            "type": "student",
            "respondent_id": str(s.id),
        }
        for s in students
    ]
    tokens = await create_tokens_bulk(campaign, respondents)

    campaign.stats["total_invited"] = (campaign.stats.get("total_invited", 0) + len(tokens))
    from datetime import datetime
    campaign.updated_at = datetime.utcnow()

    if campaign.status.value == "draft":
        from app.models.feedback_campaign import CampaignStatus
        campaign.status = CampaignStatus.ACTIVE
        campaign.actual_start = datetime.utcnow()

    await campaign.save()

    if body.get("send_email", True):
        from app.services.email_service import render_initial_email
        from app.models.email_campaign import EmailCampaign, EmailCampaignType
        from app.workers.email_tasks import send_feedback_emails

        subject, body_html = render_initial_email(
            campaign_title=campaign.title,
            institution_name=campaign.institution_id,
            custom_message="As you complete your academic journey, your feedback will shape the future of this program.",
        )
        email_camp = EmailCampaign(
            feedback_campaign_id=str(campaign.id),
            institution_id=campaign.institution_id,
            type=EmailCampaignType.INITIAL,
            subject=subject,
            body_html=body_html,
            total_recipients=len(tokens),
        )
        await email_camp.insert()
        send_feedback_emails.delay(str(campaign.id), str(email_camp.id))

    return {
        "success": True,
        "message": f"Exit survey distributed to {len(tokens)} graduating students",
        "data": {
            "distributed_to": len(tokens),
            "graduation_year": graduation_year,
        },
    }


@router.post("/campaigns/{campaign_id}/distribute", status_code=status.HTTP_200_OK)
async def distribute_exit_survey(
    campaign_id: str, current_user: IQACUser, body: DistributeRequest
):
    result = await campaign_service.distribute_campaign(
        campaign_id=campaign_id, current_user=current_user,
        send_email=body.send_email,
    )
    return {"success": True, "data": result}


@router.get("/campaigns/{campaign_id}/analytics", status_code=status.HTTP_200_OK)
async def get_exit_survey_analytics(campaign_id: str, current_user: CurrentUser):
    """Full analytics including PO self-assessment and overall satisfaction."""
    from app.analytics.aggregation_pipelines import (
        question_analytics_pipeline,
        po_attainment_pipeline,
    )
    from app.models.feedback_response import FeedbackResponse

    stats = await campaign_service.get_campaign_stats(campaign_id)
    q_analytics = await FeedbackResponse.aggregate(
        question_analytics_pipeline(campaign_id)
    ).to_list()
    po_analytics = await FeedbackResponse.aggregate(
        po_attainment_pipeline(campaign_id)
    ).to_list()

    return {
        "success": True,
        "data": {
            "response_stats": stats,
            "question_analytics": q_analytics,
            "po_self_assessment": po_analytics,
        },
    }


@router.get("/batch/{batch_year}/analytics", status_code=status.HTTP_200_OK)
async def get_batch_exit_analytics(
    batch_year: str,
    current_user: IQACUser,
    department_id: Optional[str] = None,
):
    """Aggregate exit survey analytics for an entire graduation batch."""
    from app.models.feedback_campaign import FeedbackCampaign

    query: dict = {
        "feedback_type": _FEEDBACK_TYPE,
        "institution_id": current_user.institution_id,
        "is_deleted": False,
    }
    if department_id:
        query["department_id"] = department_id

    all_campaigns = await FeedbackCampaign.find(query).to_list()

    batch_campaigns = [
        c for c in all_campaigns
        if str(c.respondent_config.get("filter", {}).get("graduation_year", "")) == str(batch_year)
        or str(c.academic_year).startswith(str(batch_year))
    ]

    if not batch_campaigns:
        return {"success": True, "data": [], "message": "No exit survey campaigns found for this batch"}

    batch_data = []
    for c in batch_campaigns:
        from app.analytics.aggregation_pipelines import question_analytics_pipeline
        from app.models.feedback_response import FeedbackResponse
        q_analytics = await FeedbackResponse.aggregate(
            question_analytics_pipeline(str(c.id))
        ).to_list()
        batch_data.append({
            "campaign_id": str(c.id),
            "campaign_title": c.title,
            "program_id": c.program_id,
            "stats": c.stats,
            "question_analytics": q_analytics,
        })

    return {"success": True, "data": batch_data}


def _to_dict(c, include_sections: bool = False) -> dict:
    d = {
        "id": str(c.id), "title": c.title, "feedback_type": c.feedback_type,
        "program_id": c.program_id, "academic_year": c.academic_year,
        "status": c.status, "stats": c.stats,
        "settings": c.settings, "created_at": c.created_at.isoformat(),
        "close_date": c.close_date.isoformat() if c.close_date else None,
    }
    if include_sections:
        d["resolved_sections"] = c.resolved_sections
    return d
