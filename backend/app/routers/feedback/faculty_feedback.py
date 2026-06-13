"""
Module 7 — Faculty Feedback
Three sub-types:
  - self_assessment: Faculty evaluates their own teaching and research
  - peer_review: Anonymous peer evaluates a colleague
  - student_on_faculty: Students rate a faculty member (separate from CO feedback)
"""
from typing import Optional

from fastapi import APIRouter, Query, status

from app.core.dependencies import CurrentUser, FacultyUser, HODUser
from app.core.exceptions import ValidationError
from app.models.feedback_template import FeedbackType
from app.schemas.campaign import CampaignCreate, DistributeRequest
from app.services import campaign_service
from app.services.token_service import create_tokens_bulk

router = APIRouter(prefix="/faculty-feedback", tags=["Faculty Feedback"])
_FEEDBACK_TYPE = FeedbackType.FACULTY_FEEDBACK


@router.get("/campaigns", status_code=status.HTTP_200_OK)
async def list_faculty_campaigns(
    current_user: CurrentUser,
    academic_year: Optional[str] = None,
    sub_type: Optional[str] = None,   # self_assessment | peer_review | student_on_faculty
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
    if sub_type:
        items = [
            c for c in items
            if c.respondent_config.get("filter", {}).get("sub_type") == sub_type
        ]
        total = len(items)
    return {
        "success": True,
        "data": [_to_dict(c) for c in items],
        "meta": {"page": page, "per_page": per_page, "total": total},
    }


@router.post("/campaigns", status_code=status.HTTP_201_CREATED)
async def create_faculty_campaign(current_user: HODUser, body: CampaignCreate):
    """
    Create a faculty feedback campaign.
    body.respondent_config.filter.sub_type: self_assessment | peer_review | student_on_faculty
    """
    body = body.model_copy(update={
        "feedback_type": _FEEDBACK_TYPE,
        "settings": {**body.settings, "allow_anonymous": True},
    })
    campaign = await campaign_service.create_campaign(body, current_user)
    return {"success": True, "message": "Faculty feedback campaign created", "data": _to_dict(campaign)}


@router.get("/self-assessment", status_code=status.HTTP_200_OK)
async def list_self_assessment_campaigns(
    current_user: FacultyUser,
    academic_year: Optional[str] = None,
):
    """List self-assessment campaigns assigned to the current faculty."""
    from app.models.feedback_campaign import FeedbackCampaign
    from app.models.feedback_token import FeedbackToken, TokenStatus

    # Find tokens assigned to this faculty
    tokens = await FeedbackToken.find(
        {
            "respondent_id": str(current_user.id),
            "respondent_type": "faculty",
        }
    ).to_list()

    campaign_ids = list({t.campaign_id for t in tokens})
    campaigns = []
    for cid in campaign_ids:
        c = await campaign_service.get_campaign(cid)
        if c and c.feedback_type == _FEEDBACK_TYPE:
            token = next((t for t in tokens if t.campaign_id == cid), None)
            campaigns.append({
                **_to_dict(c),
                "token_status": token.status if token else None,
                "token": token.token if token else None,
            })

    return {"success": True, "data": campaigns}


@router.post("/campaigns/{campaign_id}/distribute", status_code=status.HTTP_200_OK)
async def distribute_faculty_campaign(
    campaign_id: str,
    current_user: HODUser,
    body: DistributeRequest,
):
    """
    Distribute faculty feedback:
    - self_assessment: send to all faculty in department
    - peer_review: send faculty-A link about faculty-B (shuffle/assign)
    - student_on_faculty: send to enrolled students
    """
    campaign = await campaign_service.get_campaign(campaign_id)
    sub_type = campaign.respondent_config.get("filter", {}).get("sub_type", "self_assessment")

    if sub_type == "self_assessment":
        result = await _distribute_self_assessment(campaign, current_user, body)
    elif sub_type == "peer_review":
        result = await _distribute_peer_review(campaign, current_user, body)
    else:
        result = await campaign_service.distribute_campaign(
            campaign_id=campaign_id, current_user=current_user,
            send_email=body.send_email,
        )
    return {"success": True, "data": result}


@router.get("/peer-review/{faculty_id}", status_code=status.HTTP_200_OK)
async def get_faculty_peer_reviews(
    faculty_id: str,
    current_user: HODUser,
    academic_year: Optional[str] = None,
):
    """Aggregate peer reviews submitted about a specific faculty member."""
    from app.models.feedback_campaign import FeedbackCampaign
    from app.models.feedback_token import FeedbackToken
    from app.analytics.aggregation_pipelines import question_analytics_pipeline
    from app.models.feedback_response import FeedbackResponse

    tokens = await FeedbackToken.find(
        {
            "respondent_id": faculty_id,
            "respondent_type": "faculty",
        }
    ).to_list()
    peer_review_campaign_ids = [t.campaign_id for t in tokens]

    all_analytics = []
    for cid in peer_review_campaign_ids:
        analytics = await FeedbackResponse.aggregate(
            question_analytics_pipeline(cid)
        ).to_list()
        all_analytics.append({"campaign_id": cid, "analytics": analytics})

    return {"success": True, "data": all_analytics}


@router.get("/campaigns/{campaign_id}/analytics", status_code=status.HTTP_200_OK)
async def get_faculty_feedback_analytics(campaign_id: str, current_user: HODUser):
    from app.analytics.aggregation_pipelines import question_analytics_pipeline
    from app.models.feedback_response import FeedbackResponse

    stats = await campaign_service.get_campaign_stats(campaign_id)
    q_analytics = await FeedbackResponse.aggregate(
        question_analytics_pipeline(campaign_id)
    ).to_list()
    return {"success": True, "data": {"response_stats": stats, "question_analytics": q_analytics}}


async def _distribute_self_assessment(campaign, current_user, body) -> dict:
    from app.models.user import User, UserRole
    faculty_list = await User.find(
        {
            "institution_id": campaign.institution_id,
            "department_id": campaign.department_id,
            "role": UserRole.FACULTY,
            "is_active": True,
            "is_deleted": False,
        }
    ).to_list()

    respondents = [
        {"email": f.email, "name": f.full_name, "type": "faculty", "respondent_id": str(f.id)}
        for f in faculty_list
    ]
    tokens = await create_tokens_bulk(campaign, respondents)
    campaign.stats["total_invited"] = len(tokens)
    from datetime import datetime
    campaign.updated_at = datetime.utcnow()
    await campaign.save()

    if body.send_email:
        await campaign_service._queue_email_campaign(campaign, tokens, body.custom_subject, None)

    return {"total_invited": len(tokens), "sub_type": "self_assessment"}


async def _distribute_peer_review(campaign, current_user, body) -> dict:
    from app.models.user import User, UserRole
    faculty_list = await User.find(
        {
            "institution_id": campaign.institution_id,
            "department_id": campaign.department_id,
            "role": UserRole.FACULTY,
            "is_active": True,
            "is_deleted": False,
        }
    ).to_list()

    # Each faculty gets a link to review one peer (round-robin)
    respondents = []
    for i, faculty in enumerate(faculty_list):
        peer = faculty_list[(i + 1) % len(faculty_list)]
        respondents.append({
            "email": faculty.email,
            "name": faculty.full_name,
            "type": "faculty",
            "respondent_id": str(faculty.id),
        })

    tokens = await create_tokens_bulk(campaign, respondents)
    campaign.stats["total_invited"] = len(tokens)
    from datetime import datetime
    campaign.updated_at = datetime.utcnow()
    await campaign.save()

    return {"total_invited": len(tokens), "sub_type": "peer_review"}


def _to_dict(c, include_sections: bool = False) -> dict:
    d = {
        "id": str(c.id), "title": c.title, "feedback_type": c.feedback_type,
        "academic_year": c.academic_year, "semester": c.semester,
        "status": c.status, "stats": c.stats,
        "respondent_config": c.respondent_config,
        "created_at": c.created_at.isoformat(),
    }
    if include_sections:
        d["resolved_sections"] = c.resolved_sections
    return d
