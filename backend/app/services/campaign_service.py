import copy
import uuid
from datetime import datetime
from typing import Optional

import structlog
from bson import ObjectId

from app.core.config import settings
from app.core.exceptions import (
    FeedbackCampaignNotActiveError,
    NotFoundError,
    ValidationError,
    InsufficientPermissionsError,
)
from app.models.feedback_campaign import (
    CampaignStatus,
    DistributionStatus,
    FeedbackCampaign,
)
from app.models.feedback_template import FeedbackTemplate, FeedbackType
from app.models.feedback_token import FeedbackToken, TokenStatus
from app.models.user import User, UserRole
from app.schemas.campaign import CampaignCreate, CampaignUpdate

logger = structlog.get_logger()


async def get_campaign(campaign_id: str) -> FeedbackCampaign:
    campaign = await FeedbackCampaign.get(ObjectId(campaign_id))
    if not campaign or campaign.is_deleted:
        raise NotFoundError("Campaign")
    return campaign


async def list_campaigns(
    current_user: User,
    feedback_type: Optional[FeedbackType] = None,
    status: Optional[CampaignStatus] = None,
    academic_year: Optional[str] = None,
    page: int = 1,
    per_page: int = 20,
) -> tuple[list[FeedbackCampaign], int]:
    query: dict = {"is_deleted": False}

    # Role-scoped data isolation
    if current_user.role == UserRole.FACULTY:
        query["created_by"] = str(current_user.id)
    elif current_user.role == UserRole.HOD:
        query["department_id"] = current_user.department_id
    elif current_user.role in (UserRole.IQAC, UserRole.INSTITUTION_ADMIN):
        query["institution_id"] = current_user.institution_id
    else:
        query["institution_id"] = current_user.institution_id

    if feedback_type:
        query["feedback_type"] = feedback_type
    if status:
        query["status"] = status
    if academic_year:
        query["academic_year"] = academic_year

    skip = (page - 1) * per_page
    total = await FeedbackCampaign.find(query).count()
    items = (
        await FeedbackCampaign.find(query)
        .sort([("created_at", -1)])
        .skip(skip)
        .limit(per_page)
        .to_list()
    )
    return items, total


async def create_campaign(
    body: CampaignCreate,
    current_user: User,
) -> FeedbackCampaign:
    template = await FeedbackTemplate.get(ObjectId(body.template_id))
    if not template or template.is_deleted:
        raise NotFoundError("Template")

    # Resolve dynamic CO/PO questions into the sections snapshot
    resolved_sections = await _resolve_sections(
        template=template,
        subject_id=body.subject_id,
        program_id=body.program_id,
    )

    merged_settings = {**template.settings, **(body.settings or {})}

    campaign = FeedbackCampaign(
        institution_id=current_user.institution_id,
        department_id=current_user.department_id,
        title=body.title,
        description=body.description,
        feedback_type=body.feedback_type,
        template_id=body.template_id,
        academic_year=body.academic_year,
        semester=body.semester,
        subject_id=body.subject_id,
        program_id=body.program_id,
        event_id=body.event_id,
        resolved_sections=resolved_sections,
        respondent_config={
            "type": body.respondent_config.get("type", "student"),
            "filter": body.respondent_config.get("filter", {}),
            "total_invited": 0,
            "manual_respondents": body.respondent_config.get("manual_respondents", []),
        },
        scheduled_start=body.scheduled_start,
        close_date=body.close_date,
        settings=merged_settings,
        created_by=str(current_user.id),
    )
    await campaign.insert()
    logger.info("campaign_created", campaign_id=str(campaign.id), type=body.feedback_type)
    return campaign


async def update_campaign(
    campaign_id: str,
    body: CampaignUpdate,
    current_user: User,
) -> FeedbackCampaign:
    campaign = await get_campaign(campaign_id)
    _assert_can_edit(campaign, current_user)

    if campaign.status not in (CampaignStatus.DRAFT, CampaignStatus.SCHEDULED):
        raise ValidationError("Only draft or scheduled campaigns can be updated")

    for key, value in body.model_dump(exclude_none=True).items():
        setattr(campaign, key, value)
    campaign.updated_at = datetime.utcnow()
    await campaign.save()
    return campaign


async def publish_campaign(campaign_id: str, current_user: User) -> FeedbackCampaign:
    campaign = await get_campaign(campaign_id)
    _assert_can_edit(campaign, current_user)

    if campaign.status != CampaignStatus.DRAFT:
        raise ValidationError("Only draft campaigns can be published")

    if not campaign.resolved_sections:
        raise ValidationError("Campaign has no questions configured")

    campaign.status = CampaignStatus.ACTIVE
    campaign.actual_start = datetime.utcnow()
    campaign.updated_at = datetime.utcnow()
    await campaign.save()

    logger.info("campaign_published", campaign_id=campaign_id)
    return campaign


async def pause_campaign(campaign_id: str, current_user: User) -> FeedbackCampaign:
    campaign = await get_campaign(campaign_id)
    _assert_can_edit(campaign, current_user)

    if campaign.status != CampaignStatus.ACTIVE:
        raise ValidationError("Only active campaigns can be paused")

    campaign.status = CampaignStatus.PAUSED
    campaign.updated_at = datetime.utcnow()
    await campaign.save()
    return campaign


async def resume_campaign(campaign_id: str, current_user: User) -> FeedbackCampaign:
    campaign = await get_campaign(campaign_id)
    _assert_can_edit(campaign, current_user)

    if campaign.status != CampaignStatus.PAUSED:
        raise ValidationError("Only paused campaigns can be resumed")

    campaign.status = CampaignStatus.ACTIVE
    campaign.updated_at = datetime.utcnow()
    await campaign.save()
    return campaign


async def close_campaign(campaign_id: str, current_user: User) -> FeedbackCampaign:
    campaign = await get_campaign(campaign_id)
    _assert_can_edit(campaign, current_user)

    if campaign.status not in (CampaignStatus.ACTIVE, CampaignStatus.PAUSED):
        raise ValidationError("Campaign is not active or paused")

    campaign.status = CampaignStatus.CLOSED
    campaign.actual_close = datetime.utcnow()
    campaign.updated_at = datetime.utcnow()
    await campaign.save()
    return campaign


async def distribute_campaign(
    campaign_id: str,
    current_user: User,
    send_email: bool = True,
    custom_subject: Optional[str] = None,
    custom_message: Optional[str] = None,
) -> dict:
    campaign = await get_campaign(campaign_id)
    _assert_can_edit(campaign, current_user)

    if campaign.status not in (CampaignStatus.ACTIVE, CampaignStatus.DRAFT):
        raise FeedbackCampaignNotActiveError()

    respondents = await _collect_respondents(campaign)
    if not respondents:
        raise ValidationError("No respondents found for this campaign")

    from app.services.token_service import create_tokens_bulk
    tokens = await create_tokens_bulk(campaign, respondents)

    campaign.respondent_config["total_invited"] = len(tokens)
    campaign.stats["total_invited"] = len(tokens)
    campaign.distribution_status = DistributionStatus.IN_PROGRESS
    campaign.updated_at = datetime.utcnow()
    await campaign.save()

    if send_email:
        await _queue_email_campaign(campaign, tokens, custom_subject, custom_message)

    campaign.distribution_status = DistributionStatus.COMPLETED
    campaign.distribution_completed_at = datetime.utcnow()
    if campaign.status == CampaignStatus.DRAFT:
        campaign.status = CampaignStatus.ACTIVE
        campaign.actual_start = datetime.utcnow()
    await campaign.save()

    logger.info("campaign_distributed", campaign_id=campaign_id, total=len(tokens))
    return {"total_invited": len(tokens), "emails_queued": len(tokens) if send_email else 0}


async def add_manual_respondents(
    campaign_id: str,
    respondents: list[dict],
    current_user: User,
) -> dict:
    campaign = await get_campaign(campaign_id)
    _assert_can_edit(campaign, current_user)

    from app.services.token_service import create_tokens_bulk
    tokens = await create_tokens_bulk(campaign, respondents)

    campaign.stats["total_invited"] = (campaign.stats.get("total_invited", 0) + len(tokens))
    await campaign.save()
    return {"added": len(tokens)}


async def get_campaign_stats(campaign_id: str) -> dict:
    campaign = await get_campaign(campaign_id)

    total = await FeedbackToken.find({"campaign_id": campaign_id}).count()
    submitted = await FeedbackToken.find(
        {"campaign_id": campaign_id, "status": TokenStatus.SUBMITTED}
    ).count()
    opened = await FeedbackToken.find(
        {"campaign_id": campaign_id, "status": TokenStatus.OPENED}
    ).count()
    pending = await FeedbackToken.find(
        {"campaign_id": campaign_id, "status": TokenStatus.PENDING}
    ).count()
    sent = await FeedbackToken.find(
        {"campaign_id": campaign_id, "status": TokenStatus.SENT}
    ).count()

    response_rate = round((submitted / total * 100), 2) if total > 0 else 0.0

    # Update cached stats
    campaign.stats.update({
        "total_invited": total,
        "total_responses": submitted,
        "response_rate": response_rate,
    })
    campaign.updated_at = datetime.utcnow()
    await campaign.save()

    return {
        "total_invited": total,
        "total_responses": submitted,
        "opened": opened,
        "pending": pending,
        "sent": sent,
        "response_rate": response_rate,
        "status": campaign.status.value,
    }


async def update_campaign_stats_on_response(campaign_id: str) -> None:
    """Called after each new response to keep stats current."""
    campaign = await get_campaign(campaign_id)
    total = campaign.stats.get("total_invited", 0)
    submitted = await FeedbackToken.find(
        {"campaign_id": campaign_id, "status": TokenStatus.SUBMITTED}
    ).count()
    response_rate = round((submitted / total * 100), 2) if total > 0 else 0.0
    campaign.stats["total_responses"] = submitted
    campaign.stats["response_rate"] = response_rate
    campaign.stats["last_response_at"] = datetime.utcnow().isoformat()
    campaign.updated_at = datetime.utcnow()
    await campaign.save()


# ── Private helpers ────────────────────────────────────────────────────────────

def _assert_can_edit(campaign: FeedbackCampaign, user: User) -> None:
    if user.role in (UserRole.SUPER_ADMIN, UserRole.INSTITUTION_ADMIN, UserRole.IQAC):
        return
    if user.role == UserRole.HOD and campaign.department_id == user.department_id:
        return
    if campaign.created_by == str(user.id):
        return
    raise InsufficientPermissionsError("manage this campaign")


async def _resolve_sections(
    template: FeedbackTemplate,
    subject_id: Optional[str],
    program_id: Optional[str],
) -> list[dict]:
    from app.models.course_outcome import CourseOutcome
    from app.models.program_outcome import ProgramOutcome
    from app.models.program_specific_outcome import ProgramSpecificOutcome

    resolved = copy.deepcopy(template.sections)

    for section in resolved:
        if section.get("is_co_section") and subject_id:
            cos = await CourseOutcome.find(
                {"subject_id": subject_id, "is_deleted": False, "is_active": True}
            ).sort([("co_number", 1)]).to_list()

            co_questions = []
            for co in cos:
                co_questions.append({
                    "question_id": str(uuid.uuid4()),
                    "order": co.co_number,
                    "type": "rating_scale",
                    "text": f"{co.co_code}: {co.description}",
                    "help_text": f"Bloom's Level: {co.bloom_level}" if co.bloom_level else None,
                    "is_required": True,
                    "scale": {"min": 1, "max": 5, "labels": ["Poor", "Below Average", "Average", "Good", "Excellent"]},
                    "is_co_mapped": True,
                    "co_id": str(co.id),
                })
            section["questions"] = co_questions

        elif section.get("is_po_section") and program_id:
            pos = await ProgramOutcome.find(
                {"program_id": program_id, "is_deleted": False, "is_active": True}
            ).sort([("po_number", 1)]).to_list()

            po_questions = []
            for po in pos:
                po_questions.append({
                    "question_id": str(uuid.uuid4()),
                    "order": po.po_number,
                    "type": "rating_scale",
                    "text": f"{po.po_code} — {po.title}: {po.description}",
                    "is_required": True,
                    "scale": {"min": 1, "max": 5, "labels": ["Not Attained", "Below Target", "At Target", "Above Target", "Fully Attained"]},
                    "is_po_mapped": True,
                    "po_id": str(po.id),
                })
            section["questions"] = po_questions

    return resolved


async def _collect_respondents(campaign: FeedbackCampaign) -> list[dict]:
    """Fetch respondents based on campaign config."""
    respondents = []
    config = campaign.respondent_config
    resp_type = config.get("type", "student")
    filters = config.get("filter", {})

    # Manual respondents (external/alumni/recruiter)
    manual = config.get("manual_respondents", [])
    for r in manual:
        if r.get("email"):
            respondents.append({
                "email": r["email"],
                "name": r.get("name", r["email"]),
                "type": resp_type,
            })

    if manual:
        return respondents

    # Internal respondents from DB
    from app.models.user import User, UserRole

    query: dict = {
        "institution_id": campaign.institution_id,
        "is_active": True,
        "is_deleted": False,
    }

    if resp_type == "student":
        query["role"] = UserRole.STUDENT
        if filters.get("program_id"):
            query["program_id"] = filters["program_id"]
        if filters.get("department_id"):
            query["department_id"] = filters["department_id"]
    elif resp_type == "alumni":
        query["role"] = UserRole.ALUMNI
    elif resp_type == "faculty":
        query["role"] = UserRole.FACULTY
        query["department_id"] = campaign.department_id
    elif resp_type == "parent":
        query["role"] = UserRole.EXTERNAL
        query["respondent_type"] = "parent"

    users = await User.find(query).to_list()
    for u in users:
        respondents.append({
            "email": u.email,
            "name": u.full_name,
            "type": resp_type,
            "respondent_id": str(u.id),
        })

    return respondents


async def _queue_email_campaign(
    campaign: FeedbackCampaign,
    tokens: list[FeedbackToken],
    custom_subject: Optional[str],
    custom_message: Optional[str],
) -> None:
    from app.models.email_campaign import EmailCampaign, EmailCampaignType
    from app.services.email_service import render_initial_email

    subject, body_html = render_initial_email(
        campaign_title=campaign.title,
        institution_name=campaign.institution_id,
        custom_message=custom_message,
        custom_subject=custom_subject,
    )

    email_camp = EmailCampaign(
        feedback_campaign_id=str(campaign.id),
        institution_id=campaign.institution_id,
        type=EmailCampaignType.INITIAL,
        subject=subject,
        body_html=body_html,
        total_recipients=len(tokens),
    )
    await email_camp.insert()

    from app.workers.email_tasks import send_feedback_emails
    send_feedback_emails.delay(str(campaign.id), str(email_camp.id))
