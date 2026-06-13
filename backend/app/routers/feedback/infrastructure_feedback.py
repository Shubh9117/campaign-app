"""
Module 11 — Infrastructure Feedback
Annual campus facilities and environment assessment.
Covers classrooms, labs, hostel, canteen, sports, sanitation, safety.
"""
from typing import Optional

from fastapi import APIRouter, Query, status

from app.core.dependencies import CurrentUser, IQACUser
from app.models.feedback_template import FeedbackType
from app.schemas.campaign import CampaignCreate, DistributeRequest
from app.services import campaign_service

router = APIRouter(prefix="/infrastructure-feedback", tags=["Infrastructure Feedback"])
_FEEDBACK_TYPE = FeedbackType.INFRASTRUCTURE_FEEDBACK

# Standard infrastructure categories for NBA/NAAC compliance
INFRA_CATEGORIES = [
    "Classrooms & Lecture Halls",
    "Laboratories & Equipment",
    "Library & Reading Rooms",
    "Sports & Recreation Facilities",
    "Hostels & Accommodation",
    "Canteen & Dining",
    "Medical Facilities",
    "Internet & Wi-Fi Connectivity",
    "Sanitation & Hygiene",
    "Campus Safety & Security",
    "Green Campus / Environment",
    "Administrative & Support Offices",
]


@router.get("/campaigns", status_code=status.HTTP_200_OK)
async def list_infra_campaigns(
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
async def create_infra_campaign(current_user: IQACUser, body: CampaignCreate):
    body = body.model_copy(update={
        "feedback_type": _FEEDBACK_TYPE,
        "settings": {**body.settings, "allow_anonymous": False, "token_expiry_days": 21},
    })
    campaign = await campaign_service.create_campaign(body, current_user)
    return {"success": True, "message": "Infrastructure feedback campaign created", "data": _to_dict(campaign)}


@router.get("/campaigns/{campaign_id}", status_code=status.HTTP_200_OK)
async def get_infra_campaign(campaign_id: str, current_user: CurrentUser):
    campaign = await campaign_service.get_campaign(campaign_id)
    return {"success": True, "data": _to_dict(campaign, include_sections=True)}


@router.post("/campaigns/{campaign_id}/distribute", status_code=status.HTTP_200_OK)
async def distribute_infra_campaign(
    campaign_id: str, current_user: IQACUser, body: DistributeRequest
):
    result = await campaign_service.distribute_campaign(
        campaign_id=campaign_id, current_user=current_user,
        send_email=body.send_email,
    )
    return {"success": True, "data": result}


@router.get("/analytics", status_code=status.HTTP_200_OK)
async def get_infra_analytics(
    current_user: IQACUser,
    academic_year: Optional[str] = None,
):
    """Institution-wide infrastructure satisfaction analytics."""
    from app.models.feedback_campaign import FeedbackCampaign
    from app.analytics.aggregation_pipelines import question_analytics_pipeline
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
        results.append({
            "campaign_id": str(c.id),
            "title": c.title,
            "academic_year": c.academic_year,
            "stats": c.stats,
            "category_scores": _extract_category_scores(analytics),
        })
    return {
        "success": True,
        "data": results,
        "categories": INFRA_CATEGORIES,
    }


@router.get("/campaigns/{campaign_id}/analytics", status_code=status.HTTP_200_OK)
async def get_campaign_infra_analytics(campaign_id: str, current_user: IQACUser):
    from app.analytics.aggregation_pipelines import question_analytics_pipeline
    from app.models.feedback_response import FeedbackResponse

    stats = await campaign_service.get_campaign_stats(campaign_id)
    analytics = await FeedbackResponse.aggregate(
        question_analytics_pipeline(campaign_id)
    ).to_list()
    return {
        "success": True,
        "data": {
            "stats": stats,
            "analytics": analytics,
            "category_scores": _extract_category_scores(analytics),
        },
    }


def _extract_category_scores(analytics: list[dict]) -> list[dict]:
    """Map question analytics to named infrastructure categories."""
    scores = []
    for i, item in enumerate(analytics):
        avg = item.get("avg_value")
        if avg is not None:
            category = INFRA_CATEGORIES[i] if i < len(INFRA_CATEGORIES) else f"Category {i+1}"
            scores.append({"category": category, "avg_score": avg, "response_count": item.get("response_count", 0)})
    return scores


def _to_dict(c, include_sections: bool = False) -> dict:
    d = {
        "id": str(c.id), "title": c.title, "feedback_type": c.feedback_type,
        "academic_year": c.academic_year, "status": c.status, "stats": c.stats,
        "created_at": c.created_at.isoformat(),
    }
    if include_sections:
        d["resolved_sections"] = c.resolved_sections
    return d
