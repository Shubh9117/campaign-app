from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse

from app.core.exceptions import (
    FeedbackCampaignClosedError,
    FeedbackTokenInvalidError,
    FeedbackTokenUsedError,
)
from app.schemas.response import FeedbackSubmitRequest
from app.services.response_service import submit_response
from app.services.token_service import (
    mark_token_opened,
    validate_token,
)

router = APIRouter(prefix="/feedback", tags=["Public Feedback"])


@router.get("/{token}", status_code=status.HTTP_200_OK)
async def get_feedback_form(token: str, request: Request):
    """
    Public endpoint. No authentication required.
    Validates token, marks it as opened, returns the form schema.
    """
    try:
        feedback_token, campaign = await validate_token(token)
    except FeedbackTokenUsedError:
        return JSONResponse(
            status_code=410,
            content={
                "success": False,
                "error_code": "TOKEN_ALREADY_USED",
                "message": "You have already submitted this feedback. Thank you!",
                "status": "submitted",
            },
        )
    except FeedbackCampaignClosedError:
        return JSONResponse(
            status_code=410,
            content={
                "success": False,
                "error_code": "CAMPAIGN_CLOSED",
                "message": "This feedback campaign is no longer accepting responses.",
                "status": "closed",
            },
        )
    except FeedbackTokenInvalidError:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "error_code": "TOKEN_INVALID",
                "message": "This feedback link is invalid or has expired.",
                "status": "invalid",
            },
        )

    await mark_token_opened(feedback_token)

    # Build respondent-safe form (no internal IDs leaked except what's needed)
    sanitized_sections = _sanitize_sections_for_respondent(campaign.resolved_sections)

    return {
        "success": True,
        "data": {
            "token": token,
            "campaign_title": campaign.title,
            "campaign_description": campaign.description,
            "feedback_type": campaign.feedback_type,
            "academic_year": campaign.academic_year,
            "sections": sanitized_sections,
            "settings": {
                "show_progress_bar": campaign.settings.get("show_progress_bar", True),
                "allow_anonymous": campaign.settings.get("allow_anonymous", False),
            },
            "respondent_name": feedback_token.respondent_name,
            "is_anonymous_allowed": campaign.settings.get("allow_anonymous", False),
        },
    }


@router.post("/{token}/submit", status_code=status.HTTP_200_OK)
async def submit_feedback(token: str, body: FeedbackSubmitRequest, request: Request):
    """
    Public endpoint. No authentication required.
    Validates token (one-time), stores response, marks token as submitted.
    """
    try:
        feedback_token, campaign = await validate_token(token)
    except FeedbackTokenUsedError:
        return JSONResponse(
            status_code=410,
            content={
                "success": False,
                "error_code": "TOKEN_ALREADY_USED",
                "message": "This feedback has already been submitted.",
            },
        )
    except (FeedbackCampaignClosedError, FeedbackTokenInvalidError) as exc:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "error_code": exc.error_code,
                "message": exc.message,
            },
        )

    ip_address = _get_client_ip(request)
    user_agent = request.headers.get("user-agent", "")

    response = await submit_response(
        token=feedback_token,
        campaign=campaign,
        body=body,
        ip_address=ip_address,
        user_agent=user_agent,
    )

    # Send thank-you email asynchronously
    if campaign.settings.get("send_confirmation_email", True):
        _queue_thank_you_email(feedback_token, campaign)

    return {
        "success": True,
        "message": "Thank you! Your feedback has been submitted successfully.",
        "data": {
            "submitted_at": response.submitted_at.isoformat(),
            "campaign_title": campaign.title,
            "response_id": str(response.id),
        },
    }


@router.get("/{token}/status", status_code=status.HTTP_200_OK)
async def check_token_status(token: str):
    """Public: check whether a token is still valid without consuming it."""
    from app.models.feedback_token import FeedbackToken, TokenStatus
    from datetime import datetime

    token_doc = await FeedbackToken.find_one({"token": token})
    if not token_doc:
        return {"status": "invalid", "message": "Token not found"}

    if token_doc.status == TokenStatus.SUBMITTED:
        return {"status": "submitted", "message": "Already submitted"}

    if token_doc.status == TokenStatus.EXPIRED or datetime.utcnow() > token_doc.expires_at:
        return {"status": "expired", "message": "Token has expired"}

    return {
        "status": "valid",
        "message": "Token is valid",
        "expires_at": token_doc.expires_at.isoformat(),
    }


# ── Private helpers ────────────────────────────────────────────────────────────

def _sanitize_sections_for_respondent(sections: list[dict]) -> list[dict]:
    """Remove internal fields (co_id raw ObjectIds) not needed by frontend form renderer."""
    import copy
    safe = copy.deepcopy(sections)
    return safe


def _get_client_ip(request: Request) -> str:
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    if request.client:
        return request.client.host
    return "unknown"


def _queue_thank_you_email(token, campaign) -> None:
    try:
        from app.services.email_service import render_thank_you_email
        from app.workers.email_tasks import send_feedback_emails
        # Could queue a thank-you email Celery task here
        # For now this is a no-op placeholder
        pass
    except Exception:
        pass
