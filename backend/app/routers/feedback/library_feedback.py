"""Module 12 — Library Feedback"""
from typing import Optional
from fastapi import APIRouter, Query, status
from app.core.dependencies import CurrentUser, IQACUser
from app.models.feedback_template import FeedbackType
from app.schemas.campaign import CampaignCreate, DistributeRequest
from app.services import campaign_service

router = APIRouter(prefix="/library-feedback", tags=["Library Feedback"])
_FEEDBACK_TYPE = FeedbackType.LIBRARY_FEEDBACK

LIBRARY_DIMENSIONS = [
    "Physical book collection adequacy",
    "E-resources & digital library access",
    "Journal & research paper availability",
    "Library staff helpfulness",
    "Reading room ambiance & seating",
    "Library operating hours",
    "Book issue/return process",
    "Inter-library loan facility",
    "Online catalogue / OPAC system",
    "Wi-Fi and internet in library",
]


@router.get("/campaigns", status_code=status.HTTP_200_OK)
async def list_library_campaigns(
    current_user: CurrentUser,
    academic_year: Optional[str] = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
):
    items, total = await campaign_service.list_campaigns(
        current_user=current_user, feedback_type=_FEEDBACK_TYPE,
        academic_year=academic_year, page=page, per_page=per_page,
    )
    return {"success": True, "data": [_to_dict(c) for c in items],
            "meta": {"page": page, "per_page": per_page, "total": total}}


@router.post("/campaigns", status_code=status.HTTP_201_CREATED)
async def create_library_campaign(current_user: IQACUser, body: CampaignCreate):
    body = body.model_copy(update={"feedback_type": _FEEDBACK_TYPE})
    campaign = await campaign_service.create_campaign(body, current_user)
    return {"success": True, "message": "Library feedback campaign created", "data": _to_dict(campaign)}


@router.get("/campaigns/{campaign_id}", status_code=status.HTTP_200_OK)
async def get_library_campaign(campaign_id: str, current_user: CurrentUser):
    campaign = await campaign_service.get_campaign(campaign_id)
    return {"success": True, "data": _to_dict(campaign, include_sections=True)}


@router.post("/campaigns/{campaign_id}/distribute", status_code=status.HTTP_200_OK)
async def distribute_library_campaign(campaign_id: str, current_user: IQACUser, body: DistributeRequest):
    result = await campaign_service.distribute_campaign(
        campaign_id=campaign_id, current_user=current_user, send_email=body.send_email,
    )
    return {"success": True, "data": result}


@router.get("/analytics", status_code=status.HTTP_200_OK)
async def get_library_analytics(current_user: IQACUser, academic_year: Optional[str] = None):
    from app.models.feedback_campaign import FeedbackCampaign
    from app.analytics.aggregation_pipelines import question_analytics_pipeline
    from app.models.feedback_response import FeedbackResponse

    query: dict = {"institution_id": current_user.institution_id, "feedback_type": _FEEDBACK_TYPE, "is_deleted": False}
    if academic_year:
        query["academic_year"] = academic_year

    campaigns = await FeedbackCampaign.find(query).sort([("academic_year", -1)]).to_list()
    results = []
    for c in campaigns:
        analytics = await FeedbackResponse.aggregate(question_analytics_pipeline(str(c.id))).to_list()
        results.append({
            "campaign_id": str(c.id), "title": c.title,
            "academic_year": c.academic_year, "stats": c.stats, "analytics": analytics,
        })
    return {"success": True, "data": results, "dimensions": LIBRARY_DIMENSIONS}


def _to_dict(c, include_sections: bool = False) -> dict:
    d = {"id": str(c.id), "title": c.title, "feedback_type": c.feedback_type,
         "academic_year": c.academic_year, "status": c.status, "stats": c.stats,
         "created_at": c.created_at.isoformat()}
    if include_sections:
        d["resolved_sections"] = c.resolved_sections
    return d
