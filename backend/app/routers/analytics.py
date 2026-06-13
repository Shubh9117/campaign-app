"""
Analytics Router — FastAPI endpoints for analytics and AI insights.
Prefix: /analytics
"""
from typing import Any, Optional

import structlog
from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel

from app.core.dependencies import CurrentUser, HODUser, IQACUser, AdminUser
from app.models.user import UserRole

logger = structlog.get_logger()

router = APIRouter(prefix="/analytics", tags=["Analytics"])


# ── Schemas ────────────────────────────────────────────────────────────────────

class AIInsightsRequest(BaseModel):
    analytics_data: dict[str, Any] = {}
    force_refresh: bool = False


# ── Helper ─────────────────────────────────────────────────────────────────────

def _scope_institution(current_user) -> str:
    """Return institution_id scoped to the current user."""
    return current_user.institution_id or ""


def _scope_department(current_user) -> Optional[str]:
    """Return department_id for HOD-level users, None for higher roles."""
    if current_user.role == UserRole.HOD:
        return current_user.department_id
    return None


# ── Endpoints ──────────────────────────────────────────────────────────────────

@router.get("/dashboard", summary="Get dashboard statistics")
async def get_dashboard_stats(
    current_user: IQACUser,
    academic_year: Optional[str] = Query(None, description="Filter by academic year, e.g. 2024-25"),
    department_id: Optional[str] = Query(None, description="Filter by department (IQAC+ only)"),
) -> dict[str, Any]:
    """
    Returns high-level dashboard stats:
    - Campaign counts and status breakdown
    - Overall response rate
    - CO/PO attainment overview
    - Recent campaign activity

    Role scoping:
    - HOD: automatically scoped to their department
    - IQAC/Admin: can specify department_id or see institution-wide
    """
    from app.services.analytics_service import get_dashboard_stats

    institution_id = _scope_institution(current_user)
    dept_id = _scope_department(current_user) or department_id

    try:
        data = await get_dashboard_stats(
            institution_id=institution_id,
            department_id=dept_id,
            academic_year=academic_year,
        )
        return {"success": True, "data": data}
    except Exception as exc:
        logger.error("dashboard_stats_error", error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error_code": "ANALYTICS_ERROR", "message": str(exc)},
        )


@router.get("/co-attainment", summary="Get CO attainment analytics for a program")
async def get_co_attainment(
    current_user: HODUser,
    program_id: str = Query(..., description="Program ID"),
    academic_year: str = Query(..., description="Academic year, e.g. 2024-25"),
) -> dict[str, Any]:
    """
    Returns per-subject CO attainment data for a program in a given academic year.
    """
    from app.services.analytics_service import get_co_attainment_analytics

    try:
        data = await get_co_attainment_analytics(program_id=program_id, academic_year=academic_year)
        return {"success": True, "data": data}
    except Exception as exc:
        logger.error("co_attainment_error", program_id=program_id, error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error_code": "ANALYTICS_ERROR", "message": str(exc)},
        )


@router.get("/po-attainment", summary="Get PO attainment analytics for a program")
async def get_po_attainment(
    current_user: HODUser,
    program_id: str = Query(..., description="Program ID"),
    academic_year: str = Query(..., description="Academic year, e.g. 2024-25"),
) -> dict[str, Any]:
    """
    Returns PO attainment analytics with target vs actual comparison.
    Includes direct/indirect breakdown and gap analysis.
    """
    from app.services.analytics_service import get_po_attainment_analytics

    try:
        data = await get_po_attainment_analytics(program_id=program_id, academic_year=academic_year)
        return {"success": True, "data": data}
    except Exception as exc:
        logger.error("po_attainment_error", program_id=program_id, error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error_code": "ANALYTICS_ERROR", "message": str(exc)},
        )


@router.get("/trends", summary="Get multi-year PO attainment trend data")
async def get_trends(
    current_user: HODUser,
    program_id: str = Query(..., description="Program ID"),
    years: int = Query(3, ge=1, le=10, description="Number of academic years to analyze"),
) -> dict[str, Any]:
    """
    Returns multi-year PO attainment trend data for a program.
    """
    from app.services.analytics_service import get_trend_data

    try:
        data = await get_trend_data(program_id=program_id, years_count=years)
        return {"success": True, "data": data}
    except Exception as exc:
        logger.error("trend_data_error", program_id=program_id, error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error_code": "ANALYTICS_ERROR", "message": str(exc)},
        )


@router.get("/gap-analysis", summary="Get PO gap analysis for a program")
async def get_gap_analysis(
    current_user: HODUser,
    program_id: str = Query(..., description="Program ID"),
    academic_year: str = Query(..., description="Academic year"),
) -> dict[str, Any]:
    """
    Returns POs below target with gap percentage, severity classification,
    and recommended improvement actions.
    """
    from app.services.analytics_service import get_gap_analysis

    try:
        data = await get_gap_analysis(program_id=program_id, academic_year=academic_year)
        return {"success": True, "data": data}
    except Exception as exc:
        logger.error("gap_analysis_error", program_id=program_id, error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error_code": "ANALYTICS_ERROR", "message": str(exc)},
        )


@router.get("/response-rates", summary="Get response rate overview for institution")
async def get_response_rates(
    current_user: IQACUser,
    academic_year: Optional[str] = Query(None, description="Filter by academic year"),
) -> dict[str, Any]:
    """
    Returns per-campaign response rate overview for the institution.
    Includes breakdown by feedback type.
    """
    from app.services.analytics_service import get_response_rate_overview

    institution_id = _scope_institution(current_user)
    try:
        data = await get_response_rate_overview(
            institution_id=institution_id,
            academic_year=academic_year,
        )
        return {"success": True, "data": data}
    except Exception as exc:
        logger.error("response_rate_error", error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error_code": "ANALYTICS_ERROR", "message": str(exc)},
        )


@router.get("/department/{dept_id}", summary="Get department analytics summary")
async def get_department_analytics(
    dept_id: str,
    current_user: HODUser,
    academic_year: Optional[str] = Query(None, description="Filter by academic year"),
) -> dict[str, Any]:
    """
    Returns per-feedback-type statistics for a department.
    HODs are automatically scoped to their own department.
    """
    from app.services.analytics_service import get_department_summary

    # HOD can only view their own department
    if current_user.role == UserRole.HOD and current_user.department_id != dept_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"error_code": "INSUFFICIENT_PERMISSIONS", "message": "HODs can only view their own department."},
        )

    try:
        data = await get_department_summary(
            department_id=dept_id,
            academic_year=academic_year,
        )
        return {"success": True, "data": data}
    except Exception as exc:
        logger.error("department_analytics_error", dept_id=dept_id, error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error_code": "ANALYTICS_ERROR", "message": str(exc)},
        )


@router.get("/program/{program_id}", summary="Get comprehensive program analytics")
async def get_program_analytics(
    program_id: str,
    current_user: HODUser,
    academic_year: Optional[str] = Query(None, description="Academic year (defaults to current)"),
) -> dict[str, Any]:
    """
    Returns comprehensive analytics for a specific program including:
    CO attainment, PO attainment, gap summary, and campaign statistics.
    """
    from app.services.analytics_service import get_program_analytics

    try:
        data = await get_program_analytics(
            program_id=program_id,
            academic_year=academic_year,
        )
        return {"success": True, "data": data}
    except Exception as exc:
        logger.error("program_analytics_error", program_id=program_id, error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error_code": "ANALYTICS_ERROR", "message": str(exc)},
        )


@router.post(
    "/ai-insights/{campaign_id}",
    summary="Generate AI-powered insights for a campaign",
)
async def generate_ai_insights(
    campaign_id: str,
    body: AIInsightsRequest,
    current_user: IQACUser,
) -> dict[str, Any]:
    """
    Generate AI-powered insights for a campaign using the configured AI provider
    (OpenAI, Gemini, or static fallback if disabled).

    - Uses 24-hour cache by default.
    - Set `force_refresh: true` in body to bypass cache and regenerate.
    - Returns structured insights: strengths, weaknesses, recommendations, NBA/NAAC relevance.
    """
    from app.models.feedback_campaign import FeedbackCampaign
    from app.services.ai_service import generate_campaign_insights, invalidate_insights

    campaign = await FeedbackCampaign.get_or_none(campaign_id)  # type: ignore[attr-defined]
    if campaign is None:
        try:
            from bson import ObjectId
            campaign = await FeedbackCampaign.get(ObjectId(campaign_id))
        except Exception:
            campaign = None

    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error_code": "CAMPAIGN_NOT_FOUND", "message": f"Campaign {campaign_id} not found"},
        )

    # Force cache invalidation if requested
    if body.force_refresh:
        await invalidate_insights(campaign_id)

    # Build analytics_data from campaign stats if not provided in body
    analytics_data = body.analytics_data
    if not analytics_data:
        analytics_data = {
            "campaign_id": campaign_id,
            "title": campaign.title,
            "feedback_type": campaign.feedback_type,
            "academic_year": campaign.academic_year,
            **campaign.stats,
        }

    try:
        insights = await generate_campaign_insights(
            campaign_id=campaign_id,
            feedback_type=campaign.feedback_type,
            analytics_data=analytics_data,
        )
        return {"success": True, "data": insights}
    except Exception as exc:
        logger.error("ai_insights_error", campaign_id=campaign_id, error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error_code": "AI_INSIGHTS_ERROR", "message": str(exc)},
        )


@router.get(
    "/ai-insights/{campaign_id}",
    summary="Get cached AI insights for a campaign",
)
async def get_ai_insights(
    campaign_id: str,
    current_user: HODUser,
) -> dict[str, Any]:
    """
    Retrieve cached AI insights for a campaign.
    Returns 404 if no cached insights exist or cache has expired.
    """
    from app.services.ai_service import get_cached_insights

    insights = await get_cached_insights(campaign_id)
    if not insights:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error_code": "INSIGHTS_NOT_FOUND",
                "message": "No cached AI insights found for this campaign. Use POST to generate.",
            },
        )
    return {"success": True, "data": insights}


@router.delete(
    "/ai-insights/{campaign_id}",
    summary="Invalidate cached AI insights",
)
async def invalidate_ai_insights(
    campaign_id: str,
    current_user: IQACUser,
) -> dict[str, Any]:
    """
    Delete cached AI insights for a campaign.
    Useful when underlying campaign data has changed significantly.
    """
    from app.services.ai_service import invalidate_insights

    deleted = await invalidate_insights(campaign_id)
    return {
        "success": True,
        "data": {
            "campaign_id": campaign_id,
            "invalidated": deleted,
            "message": "Cache cleared." if deleted else "No cached insights found.",
        },
    }
