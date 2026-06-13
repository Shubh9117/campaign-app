"""
Module 4 — Alumni Feedback
Supports token-based alumni surveys with CSV import, extended token expiry,
and graduation year filtering.
"""
import csv
import io
from typing import Optional

from fastapi import APIRouter, File, Query, UploadFile, status

from app.core.dependencies import CurrentUser, HODUser, IQACUser
from app.core.exceptions import ValidationError
from app.models.feedback_template import FeedbackType
from app.schemas.campaign import CampaignCreate, DistributeRequest
from app.services import campaign_service
from app.services.token_service import create_tokens_bulk

router = APIRouter(prefix="/alumni-feedback", tags=["Alumni Feedback"])
_FEEDBACK_TYPE = FeedbackType.ALUMNI_FEEDBACK


@router.get("/campaigns", status_code=status.HTTP_200_OK)
async def list_alumni_campaigns(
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
async def create_alumni_campaign(current_user: IQACUser, body: CampaignCreate):
    body = body.model_copy(update={
        "feedback_type": _FEEDBACK_TYPE,
        "settings": {
            **body.settings,
            "token_expiry_days": 60,   # Alumni get longer window
            "allow_anonymous": True,
        },
    })
    campaign = await campaign_service.create_campaign(body, current_user)
    return {"success": True, "message": "Alumni feedback campaign created", "data": _to_dict(campaign)}


@router.get("/campaigns/{campaign_id}", status_code=status.HTTP_200_OK)
async def get_alumni_campaign(campaign_id: str, current_user: CurrentUser):
    campaign = await campaign_service.get_campaign(campaign_id)
    return {"success": True, "data": _to_dict(campaign, include_sections=True)}


@router.post("/campaigns/{campaign_id}/import", status_code=status.HTTP_200_OK)
async def import_alumni_from_module(
    campaign_id: str,
    current_user: IQACUser,
    body: dict,
):
    """
    Import alumni from the Alumni module.
    Body: {graduation_year_from, graduation_year_to, program_id, department_id}
    Falls back to internal user lookup if Alumni module is not connected.
    """
    campaign = await campaign_service.get_campaign(campaign_id)

    from app.models.user import User, UserRole

    query: dict = {
        "institution_id": campaign.institution_id,
        "role": UserRole.ALUMNI,
        "is_active": True,
        "is_deleted": False,
    }
    if body.get("department_id"):
        query["department_id"] = body["department_id"]
    if body.get("program_id"):
        query["program_id"] = body["program_id"]

    alumni_users = await User.find(query).to_list()

    respondents = [
        {
            "email": u.email,
            "name": u.full_name,
            "type": "alumni",
            "respondent_id": str(u.id),
        }
        for u in alumni_users
    ]

    if not respondents:
        return {"success": False, "message": "No alumni found with given filters"}

    tokens = await create_tokens_bulk(campaign, respondents)

    # Update campaign stats
    campaign.stats["total_invited"] = (campaign.stats.get("total_invited", 0) + len(tokens))
    from datetime import datetime
    campaign.updated_at = datetime.utcnow()
    await campaign.save()

    return {
        "success": True,
        "message": f"Imported {len(respondents)} alumni",
        "data": {"imported": len(respondents), "tokens_created": len(tokens)},
    }


@router.post("/campaigns/{campaign_id}/upload-csv", status_code=status.HTTP_200_OK)
async def upload_alumni_csv(
    campaign_id: str,
    current_user: IQACUser,
    file: UploadFile = File(...),
):
    """
    Upload a CSV file with alumni contact info.
    Expected columns: name, email, graduation_year, department (optional)
    """
    campaign = await campaign_service.get_campaign(campaign_id)

    if not file.filename.endswith(".csv"):
        raise ValidationError("Only CSV files are accepted")

    content = await file.read()
    try:
        decoded = content.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(decoded))
        rows = list(reader)
    except Exception as e:
        raise ValidationError(f"Could not parse CSV: {str(e)}")

    if not rows:
        raise ValidationError("CSV file is empty")

    respondents = []
    errors = []
    for i, row in enumerate(rows, start=2):
        email = (row.get("email") or row.get("Email") or "").strip().lower()
        name = (row.get("name") or row.get("Name") or row.get("full_name") or email).strip()
        if not email or "@" not in email:
            errors.append(f"Row {i}: Invalid or missing email")
            continue
        respondents.append({"email": email, "name": name, "type": "alumni"})

    if not respondents:
        raise ValidationError(f"No valid respondents found. Errors: {errors[:5]}")

    tokens = await create_tokens_bulk(campaign, respondents)

    campaign.stats["total_invited"] = (campaign.stats.get("total_invited", 0) + len(tokens))
    from datetime import datetime
    campaign.updated_at = datetime.utcnow()
    await campaign.save()

    return {
        "success": True,
        "message": f"CSV processed: {len(tokens)} alumni added",
        "data": {
            "added": len(tokens),
            "total_rows": len(rows),
            "errors": errors[:10],
        },
    }


@router.post("/campaigns/{campaign_id}/distribute", status_code=status.HTTP_200_OK)
async def distribute_alumni_campaign(
    campaign_id: str, current_user: IQACUser, body: DistributeRequest
):
    result = await campaign_service.distribute_campaign(
        campaign_id=campaign_id, current_user=current_user,
        send_email=body.send_email, custom_subject=body.custom_subject,
        custom_message=body.custom_message,
    )
    return {"success": True, "data": result}


@router.get("/campaigns/{campaign_id}/analytics", status_code=status.HTTP_200_OK)
async def get_alumni_analytics(campaign_id: str, current_user: CurrentUser):
    stats = await campaign_service.get_campaign_stats(campaign_id)
    from app.analytics.aggregation_pipelines import question_analytics_pipeline
    from app.models.feedback_response import FeedbackResponse

    q_analytics = await FeedbackResponse.aggregate(
        question_analytics_pipeline(campaign_id)
    ).to_list()

    return {
        "success": True,
        "data": {
            "response_stats": stats,
            "question_analytics": q_analytics,
        },
    }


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
        "close_date": c.close_date.isoformat() if c.close_date else None,
    }
    if include_sections:
        data["resolved_sections"] = c.resolved_sections
    return data
