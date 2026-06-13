"""
Module 14 — Placement Feedback
Dual-sided feedback:
  - Placed students rate the placement process and preparation quality.
  - Recruiters rate the placement cell, student quality, and campus culture.
"""
from typing import Optional

from fastapi import APIRouter, Query, status

from app.core.dependencies import CurrentUser, FacultyUser, IQACUser
from app.models.feedback_template import FeedbackType
from app.schemas.campaign import CampaignCreate, DistributeRequest
from app.services import campaign_service
from app.services.token_service import create_tokens_bulk

router = APIRouter(prefix="/placement-feedback", tags=["Placement Feedback"])
_FEEDBACK_TYPE = FeedbackType.PLACEMENT_FEEDBACK


@router.get("/campaigns", status_code=status.HTTP_200_OK)
async def list_placement_campaigns(
    current_user: CurrentUser,
    academic_year: Optional[str] = None,
    respondent_side: Optional[str] = None,  # student | recruiter
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
):
    items, total = await campaign_service.list_campaigns(
        current_user=current_user, feedback_type=_FEEDBACK_TYPE,
        academic_year=academic_year, page=page, per_page=per_page,
    )
    if respondent_side:
        items = [
            c for c in items
            if c.respondent_config.get("type") == respondent_side
        ]
        total = len(items)
    return {
        "success": True,
        "data": [_to_dict(c) for c in items],
        "meta": {"page": page, "per_page": per_page, "total": total},
    }


@router.post("/campaigns", status_code=status.HTTP_201_CREATED)
async def create_placement_campaign(current_user: IQACUser, body: CampaignCreate):
    body = body.model_copy(update={"feedback_type": _FEEDBACK_TYPE})
    campaign = await campaign_service.create_campaign(body, current_user)
    return {
        "success": True,
        "message": "Placement feedback campaign created",
        "data": _to_dict(campaign),
    }


@router.get("/campaigns/{campaign_id}", status_code=status.HTTP_200_OK)
async def get_placement_campaign(campaign_id: str, current_user: CurrentUser):
    campaign = await campaign_service.get_campaign(campaign_id)
    return {"success": True, "data": _to_dict(campaign, include_sections=True)}


@router.post("/campaigns/{campaign_id}/distribute-placed-students", status_code=status.HTTP_200_OK)
async def distribute_to_placed_students(
    campaign_id: str,
    current_user: IQACUser,
    body: dict,
):
    """
    Distribute placement feedback to students placed in the given academic year.
    body: {academic_year, batch_year, department_id, program_id, company_name (optional)}
    """
    campaign = await campaign_service.get_campaign(campaign_id)

    from app.models.user import User, UserRole

    query: dict = {
        "institution_id": campaign.institution_id,
        "role": UserRole.STUDENT,
        "is_active": True,
        "is_deleted": False,
    }
    if body.get("department_id"):
        query["department_id"] = body["department_id"]
    if body.get("program_id"):
        query["program_id"] = body["program_id"]

    students = await User.find(query).to_list()
    # Filter students who are placed (have placement metadata)
    placed = [
        s for s in students
        if (s.external_metadata or {}).get("is_placed", False)
    ]

    if not placed:
        return {"success": False, "message": "No placed students found with given filters"}

    respondents = [
        {"email": s.email, "name": s.full_name, "type": "student", "respondent_id": str(s.id)}
        for s in placed
    ]
    tokens = await create_tokens_bulk(campaign, respondents)
    campaign.stats["total_invited"] = (campaign.stats.get("total_invited", 0) + len(tokens))
    from datetime import datetime
    campaign.updated_at = datetime.utcnow()
    await campaign.save()

    return {
        "success": True,
        "message": f"Placement feedback sent to {len(tokens)} placed students",
        "data": {"distributed": len(tokens)},
    }


@router.post("/campaigns/{campaign_id}/distribute", status_code=status.HTTP_200_OK)
async def distribute_placement_campaign(
    campaign_id: str, current_user: IQACUser, body: DistributeRequest
):
    result = await campaign_service.distribute_campaign(
        campaign_id=campaign_id, current_user=current_user,
        send_email=body.send_email, custom_subject=body.custom_subject,
    )
    return {"success": True, "data": result}


@router.get("/analytics", status_code=status.HTTP_200_OK)
async def get_placement_analytics(
    current_user: IQACUser,
    academic_year: Optional[str] = None,
):
    from app.models.feedback_campaign import FeedbackCampaign
    from app.analytics.aggregation_pipelines import (
        question_analytics_pipeline,
        respondent_type_breakdown_pipeline,
    )
    from app.models.feedback_response import FeedbackResponse

    query: dict = {
        "institution_id": current_user.institution_id,
        "feedback_type": _FEEDBACK_TYPE,
        "is_deleted": False,
    }
    if academic_year:
        query["academic_year"] = academic_year

    campaigns = await FeedbackCampaign.find(query).sort([("academic_year", -1)]).to_list()
    results = []
    for c in campaigns:
        analytics = await FeedbackResponse.aggregate(
            question_analytics_pipeline(str(c.id))
        ).to_list()
        breakdown = await FeedbackResponse.aggregate(
            respondent_type_breakdown_pipeline(str(c.id))
        ).to_list()
        results.append({
            "campaign_id": str(c.id), "title": c.title,
            "academic_year": c.academic_year,
            "respondent_side": c.respondent_config.get("type"),
            "stats": c.stats, "analytics": analytics, "breakdown": breakdown,
        })
    return {"success": True, "data": results}


def _to_dict(c, include_sections: bool = False) -> dict:
    d = {
        "id": str(c.id), "title": c.title, "feedback_type": c.feedback_type,
        "academic_year": c.academic_year, "status": c.status, "stats": c.stats,
        "respondent_type": c.respondent_config.get("type"),
        "created_at": c.created_at.isoformat(),
    }
    if include_sections:
        d["resolved_sections"] = c.resolved_sections
    return d
