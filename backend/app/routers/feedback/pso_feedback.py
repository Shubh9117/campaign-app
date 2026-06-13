"""Module 3 — PSO Feedback"""
from typing import Optional

from fastapi import APIRouter, Query, status

from app.core.dependencies import CurrentUser, HODUser
from app.core.exceptions import ValidationError
from app.models.feedback_template import FeedbackType
from app.schemas.campaign import CampaignCreate, DistributeRequest
from app.services import campaign_service

router = APIRouter(prefix="/pso-feedback", tags=["PSO Feedback"])
_FEEDBACK_TYPE = FeedbackType.PSO_FEEDBACK


@router.get("/campaigns", status_code=status.HTTP_200_OK)
async def list_pso_campaigns(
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
async def create_pso_campaign(current_user: HODUser, body: CampaignCreate):
    if not body.program_id:
        raise ValidationError("program_id is required for PSO feedback campaigns")
    body = body.model_copy(update={"feedback_type": _FEEDBACK_TYPE})
    campaign = await campaign_service.create_campaign(body, current_user)
    return {"success": True, "message": "PSO feedback campaign created", "data": _to_dict(campaign)}


@router.get("/campaigns/{campaign_id}", status_code=status.HTTP_200_OK)
async def get_pso_campaign(campaign_id: str, current_user: CurrentUser):
    campaign = await campaign_service.get_campaign(campaign_id)
    return {"success": True, "data": _to_dict(campaign, include_sections=True)}


@router.post("/campaigns/{campaign_id}/distribute", status_code=status.HTTP_200_OK)
async def distribute_pso_campaign(
    campaign_id: str, current_user: HODUser, body: DistributeRequest
):
    result = await campaign_service.distribute_campaign(
        campaign_id=campaign_id, current_user=current_user,
        send_email=body.send_email, custom_subject=body.custom_subject,
    )
    return {"success": True, "data": result}


@router.get("/programs/{program_id}/attainment", status_code=status.HTTP_200_OK)
async def get_pso_attainment(
    program_id: str, current_user: CurrentUser, academic_year: Optional[str] = None
):
    from app.models.attainment_record import AttainmentRecord, AttainmentType

    query: dict = {"program_id": program_id, "attainment_type": AttainmentType.PSO}
    if academic_year:
        query["academic_year"] = academic_year
    records = await AttainmentRecord.find(query).sort([("academic_year", -1)]).to_list()
    return {
        "success": True,
        "data": [
            {
                "record_id": str(r.id),
                "academic_year": r.academic_year,
                "pso_attainments": r.pso_attainments,
                "calculated_at": r.calculated_at.isoformat(),
            }
            for r in records
        ],
    }


@router.get("/campaigns/{campaign_id}/attainment", status_code=status.HTTP_200_OK)
async def compute_pso_attainment(campaign_id: str, current_user: HODUser):
    campaign = await campaign_service.get_campaign(campaign_id)
    if not campaign.program_id:
        raise ValidationError("Campaign has no program linked")
    from app.analytics.attainment_calculator import calculate_pso_attainment
    result = await calculate_pso_attainment(
        campaign_id=campaign_id,
        program_id=campaign.program_id,
        academic_year=campaign.academic_year,
        department_id=campaign.department_id,
        institution_id=campaign.institution_id,
    )
    return {"success": True, "data": result}


def _to_dict(c, include_sections: bool = False) -> dict:
    data = {
        "id": str(c.id),
        "title": c.title,
        "feedback_type": c.feedback_type,
        "program_id": c.program_id,
        "academic_year": c.academic_year,
        "status": c.status,
        "stats": c.stats,
        "created_at": c.created_at.isoformat(),
    }
    if include_sections:
        data["resolved_sections"] = c.resolved_sections
    return data
