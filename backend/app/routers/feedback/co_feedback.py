"""
Module 1 — CO Feedback
Collects student ratings on Course Outcomes per subject.
Computes indirect CO attainment using NBA formula.
"""
from typing import Optional

from fastapi import APIRouter, Query, status

from app.core.dependencies import CurrentUser, FacultyUser, HODUser
from app.core.exceptions import ValidationError, http_not_found
from app.models.feedback_campaign import CampaignStatus
from app.models.feedback_template import FeedbackType
from app.schemas.campaign import CampaignCreate, DistributeRequest
from app.services import campaign_service

router = APIRouter(prefix="/co-feedback", tags=["CO Feedback"])

_FEEDBACK_TYPE = FeedbackType.CO_FEEDBACK


@router.get("/campaigns", status_code=status.HTTP_200_OK)
async def list_co_campaigns(
    current_user: CurrentUser,
    academic_year: Optional[str] = None,
    subject_id: Optional[str] = None,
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
    if subject_id:
        items = [c for c in items if c.subject_id == subject_id]
        total = len(items)
    return {
        "success": True,
        "data": [_to_dict(c) for c in items],
        "meta": {"page": page, "per_page": per_page, "total": total},
    }


@router.post("/campaigns", status_code=status.HTTP_201_CREATED)
async def create_co_campaign(current_user: FacultyUser, body: CampaignCreate):
    if body.feedback_type != _FEEDBACK_TYPE:
        body = body.model_copy(update={"feedback_type": _FEEDBACK_TYPE})
    if not body.subject_id:
        raise ValidationError("subject_id is required for CO feedback campaigns")

    # Validate subject belongs to this institution
    from app.models.subject import Subject
    from bson import ObjectId

    subject = await Subject.get(ObjectId(body.subject_id))
    if not subject or subject.institution_id != current_user.institution_id:
        raise http_not_found("Subject")

    campaign = await campaign_service.create_campaign(body, current_user)
    return {"success": True, "message": "CO feedback campaign created", "data": _to_dict(campaign)}


@router.get("/campaigns/{campaign_id}", status_code=status.HTTP_200_OK)
async def get_co_campaign(campaign_id: str, current_user: CurrentUser):
    campaign = await campaign_service.get_campaign(campaign_id)
    return {"success": True, "data": _to_dict(campaign, include_sections=True)}


@router.post("/campaigns/{campaign_id}/distribute", status_code=status.HTTP_200_OK)
async def distribute_co_campaign(
    campaign_id: str,
    current_user: FacultyUser,
    body: DistributeRequest,
):
    result = await campaign_service.distribute_campaign(
        campaign_id=campaign_id,
        current_user=current_user,
        send_email=body.send_email,
        custom_subject=body.custom_subject,
        custom_message=body.custom_message,
    )
    return {"success": True, "message": "CO feedback distributed to students", "data": result}


@router.get("/campaigns/{campaign_id}/attainment", status_code=status.HTTP_200_OK)
async def get_co_attainment(
    campaign_id: str,
    current_user: CurrentUser,
    recalculate: bool = False,
):
    """Compute / fetch CO indirect attainment for this campaign."""
    campaign = await campaign_service.get_campaign(campaign_id)

    if not campaign.subject_id:
        raise ValidationError("This campaign has no subject linked")

    from app.models.attainment_record import AttainmentRecord, AttainmentType
    from app.models.system_config import SystemConfig

    config = await SystemConfig.find_one({"institution_id": campaign.institution_id})
    target_pct = (config.attainment.get("target_percentage", 60.0) if config else 60.0)

    # Try cached record first
    if not recalculate:
        record = await AttainmentRecord.find_one(
            {
                "subject_id": campaign.subject_id,
                "academic_year": campaign.academic_year,
                "semester": campaign.semester,
                "attainment_type": AttainmentType.CO,
            }
        )
        if record:
            return {
                "success": True,
                "data": {
                    "co_attainments": record.co_attainments,
                    "summary": _build_co_summary(record.co_attainments, target_pct),
                    "calculated_at": record.calculated_at.isoformat(),
                    "from_cache": True,
                },
            }

    from app.analytics.attainment_calculator import calculate_co_attainment

    result = await calculate_co_attainment(
        campaign_id=campaign_id,
        subject_id=campaign.subject_id,
        academic_year=campaign.academic_year,
        semester=campaign.semester or 0,
        program_id=campaign.program_id or "",
        department_id=campaign.department_id,
        institution_id=campaign.institution_id,
        target_pct=target_pct,
    )
    return {"success": True, "data": {**result, "from_cache": False}}


@router.get("/subjects/{subject_id}/attainment", status_code=status.HTTP_200_OK)
async def get_subject_co_attainment(
    subject_id: str,
    current_user: CurrentUser,
    academic_year: Optional[str] = None,
    semester: Optional[int] = None,
):
    """Fetch stored CO attainment for a subject across all campaigns."""
    from app.models.attainment_record import AttainmentRecord, AttainmentType

    query: dict = {"subject_id": subject_id, "attainment_type": AttainmentType.CO}
    if academic_year:
        query["academic_year"] = academic_year
    if semester:
        query["semester"] = semester

    records = await AttainmentRecord.find(query).sort([("academic_year", -1)]).to_list()
    return {
        "success": True,
        "data": [
            {
                "record_id": str(r.id),
                "academic_year": r.academic_year,
                "semester": r.semester,
                "co_attainments": r.co_attainments,
                "calculated_at": r.calculated_at.isoformat(),
            }
            for r in records
        ],
    }


@router.get("/departments/{dept_id}/attainment", status_code=status.HTTP_200_OK)
async def get_dept_co_attainment_summary(
    dept_id: str,
    current_user: HODUser,
    academic_year: Optional[str] = None,
):
    """Department-level CO attainment summary across all subjects."""
    from app.models.attainment_record import AttainmentRecord, AttainmentType

    query: dict = {"department_id": dept_id, "attainment_type": AttainmentType.CO}
    if academic_year:
        query["academic_year"] = academic_year

    records = await AttainmentRecord.find(query).to_list()

    subject_summaries = []
    for r in records:
        config_target = 60.0
        subject_summaries.append({
            "subject_id": r.subject_id,
            "academic_year": r.academic_year,
            "semester": r.semester,
            "summary": _build_co_summary(r.co_attainments, config_target),
            "calculated_at": r.calculated_at.isoformat(),
        })

    return {"success": True, "data": subject_summaries}


def _build_co_summary(co_attainments: list[dict], target: float) -> dict:
    if not co_attainments:
        return {"total": 0, "attained": 0, "not_attained": 0, "avg_attainment": 0}
    attained = sum(1 for c in co_attainments if c.get("is_attained"))
    avg = sum(c.get("indirect_attainment", 0) for c in co_attainments) / len(co_attainments)
    return {
        "total": len(co_attainments),
        "attained": attained,
        "not_attained": len(co_attainments) - attained,
        "avg_attainment": round(avg, 2),
        "target": target,
    }


def _to_dict(c, include_sections: bool = False) -> dict:
    data = {
        "id": str(c.id),
        "title": c.title,
        "feedback_type": c.feedback_type,
        "subject_id": c.subject_id,
        "academic_year": c.academic_year,
        "semester": c.semester,
        "status": c.status,
        "stats": c.stats,
        "created_by": c.created_by,
        "created_at": c.created_at.isoformat(),
        "close_date": c.close_date.isoformat() if c.close_date else None,
    }
    if include_sections:
        data["resolved_sections"] = c.resolved_sections
    return data
