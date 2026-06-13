"""
Module 6 — Parent / Guardian Feedback
Collects guardian satisfaction on teaching quality, communication,
campus environment, and student support.
"""
import csv
import io
from typing import Optional

from fastapi import APIRouter, File, Query, UploadFile, status

from app.core.dependencies import CurrentUser, HODUser
from app.core.exceptions import ValidationError
from app.models.feedback_template import FeedbackType
from app.schemas.campaign import CampaignCreate, DistributeRequest
from app.services import campaign_service
from app.services.token_service import create_tokens_bulk

router = APIRouter(prefix="/parent-feedback", tags=["Parent Feedback"])
_FEEDBACK_TYPE = FeedbackType.PARENT_FEEDBACK


@router.get("/campaigns", status_code=status.HTTP_200_OK)
async def list_parent_campaigns(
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
async def create_parent_campaign(current_user: HODUser, body: CampaignCreate):
    body = body.model_copy(update={
        "feedback_type": _FEEDBACK_TYPE,
        "settings": {**body.settings, "allow_anonymous": True, "token_expiry_days": 45},
    })
    campaign = await campaign_service.create_campaign(body, current_user)
    return {"success": True, "message": "Parent feedback campaign created", "data": _to_dict(campaign)}


@router.post("/campaigns/{campaign_id}/import-from-students", status_code=status.HTTP_200_OK)
async def import_parents_from_students(
    campaign_id: str,
    current_user: HODUser,
    body: dict,
):
    """
    Fetch parent contact emails from student profiles.
    Requires student records to have parent_email in external_metadata.
    Body: {department_id, program_id, semester}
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

    respondents = []
    for s in students:
        parent_email = (s.external_metadata or {}).get("parent_email")
        parent_name = (s.external_metadata or {}).get("parent_name", f"Parent of {s.full_name}")
        if parent_email and "@" in parent_email:
            respondents.append({
                "email": parent_email.lower().strip(),
                "name": parent_name,
                "type": "parent",
            })

    if not respondents:
        return {
            "success": False,
            "message": "No parent emails found. Ensure student records have parent_email in metadata.",
        }

    tokens = await create_tokens_bulk(campaign, respondents)
    campaign.stats["total_invited"] = (campaign.stats.get("total_invited", 0) + len(tokens))
    from datetime import datetime
    campaign.updated_at = datetime.utcnow()
    await campaign.save()

    return {
        "success": True,
        "message": f"Added {len(tokens)} parent contacts",
        "data": {"added": len(tokens)},
    }


@router.post("/campaigns/{campaign_id}/upload-csv", status_code=status.HTTP_200_OK)
async def upload_parent_csv(
    campaign_id: str,
    current_user: HODUser,
    file: UploadFile = File(...),
):
    """
    CSV columns: student_name, parent_name, parent_email
    """
    campaign = await campaign_service.get_campaign(campaign_id)

    content = await file.read()
    try:
        reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig")))
        rows = list(reader)
    except Exception as e:
        raise ValidationError(f"Could not parse CSV: {e}")

    respondents = []
    errors = []
    for i, row in enumerate(rows, start=2):
        email = (row.get("parent_email") or row.get("email") or "").strip().lower()
        name = (row.get("parent_name") or row.get("name") or email).strip()
        if not email or "@" not in email:
            errors.append(f"Row {i}: Invalid email")
            continue
        respondents.append({"email": email, "name": name, "type": "parent"})

    if not respondents:
        raise ValidationError("No valid parent records in CSV")

    tokens = await create_tokens_bulk(campaign, respondents)
    campaign.stats["total_invited"] = (campaign.stats.get("total_invited", 0) + len(tokens))
    from datetime import datetime
    campaign.updated_at = datetime.utcnow()
    await campaign.save()

    return {
        "success": True,
        "data": {"added": len(tokens), "errors": errors[:10]},
    }


@router.post("/campaigns/{campaign_id}/distribute", status_code=status.HTTP_200_OK)
async def distribute_parent_campaign(
    campaign_id: str, current_user: HODUser, body: DistributeRequest
):
    result = await campaign_service.distribute_campaign(
        campaign_id=campaign_id, current_user=current_user,
        send_email=body.send_email, custom_subject=body.custom_subject,
    )
    return {"success": True, "data": result}


@router.get("/campaigns/{campaign_id}/analytics", status_code=status.HTTP_200_OK)
async def get_parent_analytics(campaign_id: str, current_user: HODUser):
    from app.analytics.aggregation_pipelines import question_analytics_pipeline
    from app.models.feedback_response import FeedbackResponse

    stats = await campaign_service.get_campaign_stats(campaign_id)
    q_analytics = await FeedbackResponse.aggregate(
        question_analytics_pipeline(campaign_id)
    ).to_list()
    return {"success": True, "data": {"response_stats": stats, "question_analytics": q_analytics}}


def _to_dict(c, include_sections: bool = False) -> dict:
    d = {
        "id": str(c.id), "title": c.title, "feedback_type": c.feedback_type,
        "academic_year": c.academic_year, "status": c.status, "stats": c.stats,
        "created_at": c.created_at.isoformat(),
    }
    if include_sections:
        d["resolved_sections"] = c.resolved_sections
    return d
