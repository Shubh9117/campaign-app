"""
Module 2 — PO Feedback
Collects stakeholder ratings on Program Outcomes.
Computes indirect PO attainment; combines with direct for final PO attainment.
"""
from typing import Optional

from fastapi import APIRouter, Query, status

from app.core.dependencies import CurrentUser, HODUser, IQACUser
from app.core.exceptions import ValidationError
from app.models.feedback_campaign import CampaignStatus
from app.models.feedback_template import FeedbackType
from app.schemas.campaign import CampaignCreate, DistributeRequest
from app.services import campaign_service

router = APIRouter(prefix="/po-feedback", tags=["PO Feedback"])

_FEEDBACK_TYPE = FeedbackType.PO_FEEDBACK


@router.get("/campaigns", status_code=status.HTTP_200_OK)
async def list_po_campaigns(
    current_user: CurrentUser,
    academic_year: Optional[str] = None,
    program_id: Optional[str] = None,
    campaign_status: Optional[CampaignStatus] = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
):
    items, total = await campaign_service.list_campaigns(
        current_user=current_user,
        feedback_type=_FEEDBACK_TYPE,
        status=campaign_status,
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
async def create_po_campaign(current_user: HODUser, body: CampaignCreate):
    if not body.program_id:
        raise ValidationError("program_id is required for PO feedback campaigns")
    body = body.model_copy(update={"feedback_type": _FEEDBACK_TYPE})
    campaign = await campaign_service.create_campaign(body, current_user)
    return {"success": True, "message": "PO feedback campaign created", "data": _to_dict(campaign)}


@router.get("/campaigns/{campaign_id}", status_code=status.HTTP_200_OK)
async def get_po_campaign(campaign_id: str, current_user: CurrentUser):
    campaign = await campaign_service.get_campaign(campaign_id)
    return {"success": True, "data": _to_dict(campaign, include_sections=True)}


@router.post("/campaigns/{campaign_id}/distribute", status_code=status.HTTP_200_OK)
async def distribute_po_campaign(
    campaign_id: str, current_user: HODUser, body: DistributeRequest
):
    result = await campaign_service.distribute_campaign(
        campaign_id=campaign_id,
        current_user=current_user,
        send_email=body.send_email,
        custom_subject=body.custom_subject,
        custom_message=body.custom_message,
    )
    return {"success": True, "data": result}


@router.get("/programs/{program_id}/attainment", status_code=status.HTTP_200_OK)
async def get_po_attainment(
    program_id: str,
    current_user: CurrentUser,
    academic_year: Optional[str] = None,
):
    """Fetch stored PO attainment for a program."""
    from app.models.attainment_record import AttainmentRecord, AttainmentType

    query: dict = {"program_id": program_id, "attainment_type": AttainmentType.PO}
    if academic_year:
        query["academic_year"] = academic_year

    records = await AttainmentRecord.find(query).sort([("academic_year", -1)]).to_list()
    return {
        "success": True,
        "data": [
            {
                "record_id": str(r.id),
                "academic_year": r.academic_year,
                "po_attainments": r.po_attainments,
                "calculated_at": r.calculated_at.isoformat(),
            }
            for r in records
        ],
    }


@router.get("/programs/{program_id}/indirect", status_code=status.HTTP_200_OK)
async def compute_indirect_po(
    program_id: str,
    current_user: HODUser,
    academic_year: str = Query(...),
):
    """Aggregate all PO feedback campaigns for the year and compute indirect attainment."""
    from app.models.feedback_campaign import FeedbackCampaign

    po_campaign_types = [
        FeedbackType.PO_FEEDBACK,
        FeedbackType.ALUMNI_FEEDBACK,
        FeedbackType.EXIT_SURVEY,
        FeedbackType.RECRUITER_FEEDBACK,
    ]
    campaigns = await FeedbackCampaign.find(
        {
            "program_id": program_id,
            "academic_year": academic_year,
            "feedback_type": {"$in": [t.value for t in po_campaign_types]},
            "status": "closed",
            "is_deleted": False,
        }
    ).to_list()

    if not campaigns:
        return {"success": False, "message": "No closed PO feedback campaigns found for this year"}

    from app.analytics.attainment_calculator import calculate_po_indirect_attainment

    result = await calculate_po_indirect_attainment(
        campaign_ids=[str(c.id) for c in campaigns],
        program_id=program_id,
        academic_year=academic_year,
        department_id=current_user.department_id,
        institution_id=current_user.institution_id,
    )
    return {"success": True, "data": result}


@router.post("/programs/{program_id}/combine-attainment", status_code=status.HTTP_200_OK)
async def combine_po_attainment(
    program_id: str,
    current_user: HODUser,
    body: dict,
):
    """
    Combine direct + indirect PO attainment.
    Body: {academic_year, direct_attainment: {po_code: pct}, direct_weight, indirect_weight}
    """
    from app.analytics.attainment_calculator import combine_direct_indirect_po

    result = await combine_direct_indirect_po(
        program_id=program_id,
        academic_year=body["academic_year"],
        direct_attainment=body.get("direct_attainment", {}),
        direct_weight=body.get("direct_weight", 0.8),
        indirect_weight=body.get("indirect_weight", 0.2),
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
