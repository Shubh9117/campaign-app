"""
Module 9 — Curriculum Feedback
Program-wise curriculum review by students, faculty, and alumni.
Covers content relevance, depth, industry alignment, and CO coverage.
"""
from typing import Optional

from fastapi import APIRouter, Query, status

from app.core.dependencies import CurrentUser, FacultyUser, HODUser, IQACUser
from app.core.exceptions import ValidationError
from app.models.feedback_template import FeedbackType
from app.schemas.campaign import CampaignCreate, DistributeRequest
from app.services import campaign_service

router = APIRouter(prefix="/curriculum-feedback", tags=["Curriculum Feedback"])
_FEEDBACK_TYPE = FeedbackType.CURRICULUM_FEEDBACK


@router.get("/campaigns", status_code=status.HTTP_200_OK)
async def list_curriculum_campaigns(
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
async def create_curriculum_campaign(current_user: HODUser, body: CampaignCreate):
    if not body.program_id:
        raise ValidationError("program_id is required for curriculum feedback")
    body = body.model_copy(update={"feedback_type": _FEEDBACK_TYPE})
    campaign = await campaign_service.create_campaign(body, current_user)
    return {"success": True, "message": "Curriculum feedback campaign created", "data": _to_dict(campaign)}


@router.get("/campaigns/{campaign_id}", status_code=status.HTTP_200_OK)
async def get_curriculum_campaign(campaign_id: str, current_user: CurrentUser):
    campaign = await campaign_service.get_campaign(campaign_id)
    return {"success": True, "data": _to_dict(campaign, include_sections=True)}


@router.post("/campaigns/{campaign_id}/distribute", status_code=status.HTTP_200_OK)
async def distribute_curriculum_campaign(
    campaign_id: str, current_user: HODUser, body: DistributeRequest
):
    """
    Distribute to students, faculty, or both depending on respondent_config.type.
    """
    result = await campaign_service.distribute_campaign(
        campaign_id=campaign_id, current_user=current_user,
        send_email=body.send_email, custom_subject=body.custom_subject,
        custom_message=body.custom_message,
    )
    return {"success": True, "data": result}


@router.get("/programs/{program_id}/analytics", status_code=status.HTTP_200_OK)
async def get_curriculum_analytics(
    program_id: str,
    current_user: CurrentUser,
    academic_year: Optional[str] = None,
):
    """Aggregated curriculum satisfaction across all campaigns for a program."""
    from app.models.feedback_campaign import FeedbackCampaign
    from app.analytics.aggregation_pipelines import question_analytics_pipeline
    from app.models.feedback_response import FeedbackResponse

    query: dict = {
        "program_id": program_id,
        "feedback_type": _FEEDBACK_TYPE,
        "is_deleted": False,
    }
    if academic_year:
        query["academic_year"] = academic_year

    campaigns = await FeedbackCampaign.find(query).to_list()
    results = []
    for c in campaigns:
        analytics = await FeedbackResponse.aggregate(
            question_analytics_pipeline(str(c.id))
        ).to_list()
        results.append({
            "campaign_id": str(c.id),
            "title": c.title,
            "academic_year": c.academic_year,
            "stats": c.stats,
            "analytics": analytics,
        })
    return {"success": True, "data": results}


def _to_dict(c, include_sections: bool = False) -> dict:
    d = {
        "id": str(c.id), "title": c.title, "feedback_type": c.feedback_type,
        "program_id": c.program_id, "academic_year": c.academic_year,
        "status": c.status, "stats": c.stats, "created_at": c.created_at.isoformat(),
    }
    if include_sections:
        d["resolved_sections"] = c.resolved_sections
    return d
