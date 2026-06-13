"""
Module 15 — Mentoring Feedback
Bidirectional mentor-mentee feedback cycle.
  - Students rate their assigned mentor (faculty).
  - Mentors optionally rate their mentee group's engagement.
HODs view aggregated mentor effectiveness reports.
"""
from typing import Optional

from fastapi import APIRouter, Query, status

from app.core.dependencies import CurrentUser, FacultyUser, HODUser
from app.models.feedback_template import FeedbackType
from app.schemas.campaign import CampaignCreate, DistributeRequest
from app.services import campaign_service
from app.services.token_service import create_tokens_bulk

router = APIRouter(prefix="/mentoring-feedback", tags=["Mentoring Feedback"])
_FEEDBACK_TYPE = FeedbackType.MENTORING_FEEDBACK


@router.get("/campaigns", status_code=status.HTTP_200_OK)
async def list_mentoring_campaigns(
    current_user: CurrentUser,
    academic_year: Optional[str] = None,
    direction: Optional[str] = None,  # student_to_mentor | mentor_to_student
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
):
    items, total = await campaign_service.list_campaigns(
        current_user=current_user, feedback_type=_FEEDBACK_TYPE,
        academic_year=academic_year, page=page, per_page=per_page,
    )
    if direction:
        items = [
            c for c in items
            if c.respondent_config.get("filter", {}).get("direction") == direction
        ]
        total = len(items)
    return {
        "success": True,
        "data": [_to_dict(c) for c in items],
        "meta": {"page": page, "per_page": per_page, "total": total},
    }


@router.post("/campaigns", status_code=status.HTTP_201_CREATED)
async def create_mentoring_campaign(current_user: HODUser, body: CampaignCreate):
    """
    body.respondent_config.filter.direction: student_to_mentor | mentor_to_student
    body.respondent_config.filter.mentor_id: (for student_to_mentor — which mentor's students)
    """
    body = body.model_copy(update={
        "feedback_type": _FEEDBACK_TYPE,
        "settings": {**body.settings, "allow_anonymous": True},
    })
    campaign = await campaign_service.create_campaign(body, current_user)
    return {"success": True, "message": "Mentoring feedback campaign created", "data": _to_dict(campaign)}


@router.get("/campaigns/{campaign_id}", status_code=status.HTTP_200_OK)
async def get_mentoring_campaign(campaign_id: str, current_user: CurrentUser):
    campaign = await campaign_service.get_campaign(campaign_id)
    return {"success": True, "data": _to_dict(campaign, include_sections=True)}


@router.post("/campaigns/{campaign_id}/distribute-mentor-students", status_code=status.HTTP_200_OK)
async def distribute_to_mentor_students(
    campaign_id: str,
    current_user: HODUser,
    body: dict,
):
    """
    Distribute mentoring feedback to all students assigned to a mentor.
    body: {mentor_id, academic_year}
    """
    campaign = await campaign_service.get_campaign(campaign_id)
    mentor_id = body.get("mentor_id")
    if not mentor_id:
        from app.core.exceptions import ValidationError
        raise ValidationError("mentor_id is required")

    from app.models.user import User, UserRole

    # Students who have this faculty as their mentor (stored in external_metadata.mentor_id)
    all_students = await User.find(
        {
            "institution_id": campaign.institution_id,
            "role": UserRole.STUDENT,
            "is_active": True,
            "is_deleted": False,
        }
    ).to_list()

    mentee_students = [
        s for s in all_students
        if str((s.external_metadata or {}).get("mentor_id", "")) == str(mentor_id)
    ]

    if not mentee_students:
        return {
            "success": False,
            "message": "No mentees found for this mentor. Ensure student records have mentor_id in metadata.",
        }

    respondents = [
        {"email": s.email, "name": s.full_name, "type": "student", "respondent_id": str(s.id)}
        for s in mentee_students
    ]
    tokens = await create_tokens_bulk(campaign, respondents)
    campaign.stats["total_invited"] = (campaign.stats.get("total_invited", 0) + len(tokens))
    from datetime import datetime
    campaign.updated_at = datetime.utcnow()
    await campaign.save()

    return {
        "success": True,
        "message": f"Mentoring feedback sent to {len(tokens)} mentees",
        "data": {"distributed": len(tokens), "mentor_id": mentor_id},
    }


@router.post("/campaigns/{campaign_id}/distribute", status_code=status.HTTP_200_OK)
async def distribute_mentoring_campaign(
    campaign_id: str, current_user: HODUser, body: DistributeRequest
):
    result = await campaign_service.distribute_campaign(
        campaign_id=campaign_id, current_user=current_user, send_email=body.send_email,
    )
    return {"success": True, "data": result}


@router.get("/mentor/{faculty_id}/analytics", status_code=status.HTTP_200_OK)
async def get_mentor_analytics(
    faculty_id: str,
    current_user: HODUser,
    academic_year: Optional[str] = None,
):
    """
    Aggregate all mentoring feedback about a specific faculty mentor.
    Shows how students rate their mentor's guidance, availability, and support.
    """
    from app.models.feedback_campaign import FeedbackCampaign
    from app.models.feedback_token import FeedbackToken
    from app.analytics.aggregation_pipelines import question_analytics_pipeline
    from app.models.feedback_response import FeedbackResponse

    query: dict = {
        "institution_id": current_user.institution_id,
        "feedback_type": _FEEDBACK_TYPE,
        "is_deleted": False,
    }
    if academic_year:
        query["academic_year"] = academic_year

    all_campaigns = await FeedbackCampaign.find(query).to_list()
    mentor_campaigns = [
        c for c in all_campaigns
        if c.respondent_config.get("filter", {}).get("mentor_id") == faculty_id
    ]

    results = []
    for c in mentor_campaigns:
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

    return {
        "success": True,
        "data": {
            "mentor_id": faculty_id,
            "campaigns": results,
            "total_campaigns": len(results),
        },
    }


def _to_dict(c, include_sections: bool = False) -> dict:
    d = {
        "id": str(c.id), "title": c.title, "feedback_type": c.feedback_type,
        "academic_year": c.academic_year, "semester": c.semester,
        "status": c.status, "stats": c.stats,
        "direction": c.respondent_config.get("filter", {}).get("direction"),
        "mentor_id": c.respondent_config.get("filter", {}).get("mentor_id"),
        "created_at": c.created_at.isoformat(),
    }
    if include_sections:
        d["resolved_sections"] = c.resolved_sections
    return d
