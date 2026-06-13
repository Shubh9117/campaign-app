"""
Module 5 — Recruiter / Employer Feedback
Industry recruiters and MOU partner companies rate graduate competencies.
Linked to Placement and MOU modules.
"""
from typing import Optional

from fastapi import APIRouter, Query, status

from app.core.dependencies import CurrentUser, IQACUser
from app.models.feedback_template import FeedbackType
from app.schemas.campaign import CampaignCreate, DistributeRequest
from app.services import campaign_service
from app.services.token_service import create_tokens_bulk

router = APIRouter(prefix="/recruiter-feedback", tags=["Recruiter Feedback"])
_FEEDBACK_TYPE = FeedbackType.RECRUITER_FEEDBACK


@router.get("/campaigns", status_code=status.HTTP_200_OK)
async def list_recruiter_campaigns(
    current_user: CurrentUser,
    academic_year: Optional[str] = None,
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
    return {
        "success": True,
        "data": [_to_dict(c) for c in items],
        "meta": {"page": page, "per_page": per_page, "total": total},
    }


@router.post("/campaigns", status_code=status.HTTP_201_CREATED)
async def create_recruiter_campaign(current_user: IQACUser, body: CampaignCreate):
    body = body.model_copy(update={
        "feedback_type": _FEEDBACK_TYPE,
        "settings": {**body.settings, "token_expiry_days": 90, "allow_anonymous": True},
    })
    campaign = await campaign_service.create_campaign(body, current_user)
    return {"success": True, "message": "Recruiter feedback campaign created", "data": _to_dict(campaign)}


@router.post("/campaigns/{campaign_id}/import-mou", status_code=status.HTTP_200_OK)
async def import_from_mou(
    campaign_id: str,
    current_user: IQACUser,
    body: dict,
):
    """
    Import recruiter contacts from MOU module or manual list.
    Body: {recruiters: [{name, email, company, designation}]}
    Falls back to MOU integration if configured.
    """
    campaign = await campaign_service.get_campaign(campaign_id)
    manual_recruiters = body.get("recruiters", [])

    if not manual_recruiters:
        # Try MOU integration
        try:
            from app.integrations.mou_integration import MOUIntegration
            client = MOUIntegration()
            mou_contacts = await client.get_recruiter_contacts(
                institution_id=campaign.institution_id,
                department_id=campaign.department_id,
            )
            manual_recruiters = mou_contacts
        except Exception:
            return {"success": False, "message": "No recruiters provided and MOU module unavailable"}

    respondents = [
        {
            "email": r["email"],
            "name": r.get("name", r["email"]),
            "type": "recruiter",
        }
        for r in manual_recruiters
        if r.get("email")
    ]

    if not respondents:
        return {"success": False, "message": "No valid recruiter emails found"}

    tokens = await create_tokens_bulk(campaign, respondents)

    campaign.stats["total_invited"] = (campaign.stats.get("total_invited", 0) + len(tokens))
    from datetime import datetime
    campaign.updated_at = datetime.utcnow()
    await campaign.save()

    return {
        "success": True,
        "message": f"Added {len(tokens)} recruiters",
        "data": {"added": len(tokens)},
    }


@router.post("/campaigns/{campaign_id}/distribute", status_code=status.HTTP_200_OK)
async def distribute_recruiter_campaign(
    campaign_id: str, current_user: IQACUser, body: DistributeRequest
):
    result = await campaign_service.distribute_campaign(
        campaign_id=campaign_id, current_user=current_user,
        send_email=body.send_email, custom_subject=body.custom_subject,
        custom_message=body.custom_message,
    )
    return {"success": True, "data": result}


@router.get("/campaigns/{campaign_id}/analytics", status_code=status.HTTP_200_OK)
async def get_recruiter_analytics(campaign_id: str, current_user: CurrentUser):
    from app.analytics.aggregation_pipelines import question_analytics_pipeline, respondent_type_breakdown_pipeline
    from app.models.feedback_response import FeedbackResponse

    stats = await campaign_service.get_campaign_stats(campaign_id)
    q_analytics = await FeedbackResponse.aggregate(
        question_analytics_pipeline(campaign_id)
    ).to_list()

    return {
        "success": True,
        "data": {"response_stats": stats, "question_analytics": q_analytics},
    }


def _to_dict(c, include_sections: bool = False) -> dict:
    data = {
        "id": str(c.id), "title": c.title,
        "feedback_type": c.feedback_type,
        "academic_year": c.academic_year,
        "status": c.status, "stats": c.stats,
        "created_at": c.created_at.isoformat(),
    }
    if include_sections:
        data["resolved_sections"] = c.resolved_sections
    return data
