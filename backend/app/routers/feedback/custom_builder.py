"""
Module 16 — Custom Feedback Builder
Full drag-and-drop form builder API.
Supports all question types, sections, conditional logic,
question bank, save-as-template, and publish-as-campaign.
"""
import uuid
from datetime import datetime
from typing import Any, Optional

from fastapi import APIRouter, Query, status

from app.core.dependencies import CurrentUser, FacultyUser, HODUser, IQACUser
from app.core.exceptions import NotFoundError, InsufficientPermissionsError, ValidationError
from app.models.feedback_template import FeedbackTemplate, FeedbackType
from app.models.user import UserRole
from app.services import campaign_service
from app.services.template_service import get_template

router = APIRouter(prefix="/custom-builder", tags=["Custom Feedback Builder"])


# ── Form CRUD ──────────────────────────────────────────────────────────────────

@router.get("/forms", status_code=status.HTTP_200_OK)
async def list_custom_forms(
    current_user: CurrentUser,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
):
    skip = (page - 1) * per_page
    query: dict = {
        "feedback_type": FeedbackType.CUSTOM,
        "is_system_template": False,
        "is_deleted": False,
        "$or": [
            {"institution_id": current_user.institution_id},
            {"created_by": str(current_user.id)},
        ],
    }
    total = await FeedbackTemplate.find(query).count()
    forms = (
        await FeedbackTemplate.find(query)
        .sort([("created_at", -1)])
        .skip(skip)
        .limit(per_page)
        .to_list()
    )
    return {
        "success": True,
        "data": [_form_to_dict(f) for f in forms],
        "meta": {"page": page, "per_page": per_page, "total": total},
    }


@router.post("/forms", status_code=status.HTTP_201_CREATED)
async def create_custom_form(current_user: FacultyUser, body: dict):
    """
    Create a blank or pre-populated custom form.
    Body: {name, description, sections (optional), settings (optional)}
    """
    name = body.get("name", "").strip()
    if not name:
        raise ValidationError("Form name is required")

    sections = _normalize_sections(body.get("sections", []))
    default_settings = {
        "allow_anonymous": False, "show_progress_bar": True,
        "one_time_submission": True, "token_expiry_days": 30,
        "enable_reminders": True, "reminder_days": [3, 7],
        "min_responses_for_report": 5,
    }

    form = FeedbackTemplate(
        institution_id=current_user.institution_id,
        department_id=current_user.department_id,
        name=name,
        description=body.get("description"),
        feedback_type=FeedbackType.CUSTOM,
        sections=sections if sections else [_blank_section()],
        settings={**default_settings, **(body.get("settings") or {})},
        created_by=str(current_user.id),
    )
    await form.insert()
    return {"success": True, "message": "Form created", "data": _form_to_dict(form)}


@router.get("/forms/{form_id}", status_code=status.HTTP_200_OK)
async def get_custom_form(form_id: str, current_user: CurrentUser):
    form = await _get_form(form_id, current_user)
    return {"success": True, "data": _form_to_dict(form)}


@router.put("/forms/{form_id}", status_code=status.HTTP_200_OK)
async def update_custom_form(form_id: str, current_user: CurrentUser, body: dict):
    form = await _get_form(form_id, current_user)
    _assert_owner(form, current_user)

    if "name" in body:
        form.name = body["name"].strip()
    if "description" in body:
        form.description = body["description"]
    if "sections" in body:
        form.sections = _normalize_sections(body["sections"])
    if "settings" in body:
        form.settings = {**form.settings, **body["settings"]}

    form.updated_at = datetime.utcnow()
    await form.save()
    return {"success": True, "message": "Form updated", "data": _form_to_dict(form)}


@router.delete("/forms/{form_id}", status_code=status.HTTP_200_OK)
async def delete_custom_form(form_id: str, current_user: CurrentUser):
    form = await _get_form(form_id, current_user)
    _assert_owner(form, current_user)
    form.is_deleted = True
    form.updated_at = datetime.utcnow()
    await form.save()
    return {"success": True, "message": "Form deleted"}


# ── Section Management ─────────────────────────────────────────────────────────

@router.post("/forms/{form_id}/sections", status_code=status.HTTP_201_CREATED)
async def add_section(form_id: str, current_user: CurrentUser, body: dict):
    form = await _get_form(form_id, current_user)
    _assert_owner(form, current_user)

    section = {
        "section_id": str(uuid.uuid4()),
        "order": len(form.sections) + 1,
        "title": body.get("title", "New Section"),
        "description": body.get("description", ""),
        "is_co_section": False,
        "is_po_section": False,
        "questions": [],
    }
    form.sections.append(section)
    form.updated_at = datetime.utcnow()
    await form.save()
    return {"success": True, "data": section}


@router.put("/forms/{form_id}/sections/{section_id}", status_code=status.HTTP_200_OK)
async def update_section(
    form_id: str, section_id: str, current_user: CurrentUser, body: dict
):
    form = await _get_form(form_id, current_user)
    _assert_owner(form, current_user)

    for section in form.sections:
        if section["section_id"] == section_id:
            for key in ("title", "description", "order"):
                if key in body:
                    section[key] = body[key]
            break
    else:
        raise NotFoundError("Section")

    form.updated_at = datetime.utcnow()
    await form.save()
    return {"success": True, "message": "Section updated"}


@router.delete("/forms/{form_id}/sections/{section_id}", status_code=status.HTTP_200_OK)
async def delete_section(form_id: str, section_id: str, current_user: CurrentUser):
    form = await _get_form(form_id, current_user)
    _assert_owner(form, current_user)
    form.sections = [s for s in form.sections if s["section_id"] != section_id]
    form.updated_at = datetime.utcnow()
    await form.save()
    return {"success": True, "message": "Section deleted"}


@router.post("/forms/{form_id}/sections/reorder", status_code=status.HTTP_200_OK)
async def reorder_sections(form_id: str, current_user: CurrentUser, body: dict):
    """body: {order: ["section_id_1", "section_id_2", ...]}"""
    form = await _get_form(form_id, current_user)
    _assert_owner(form, current_user)

    order_map = {sid: idx for idx, sid in enumerate(body.get("order", []))}
    for s in form.sections:
        s["order"] = order_map.get(s["section_id"], s["order"])
    form.sections.sort(key=lambda s: s["order"])
    form.updated_at = datetime.utcnow()
    await form.save()
    return {"success": True, "message": "Sections reordered"}


# ── Question Management ────────────────────────────────────────────────────────

@router.post("/forms/{form_id}/sections/{section_id}/questions", status_code=status.HTTP_201_CREATED)
async def add_question(
    form_id: str, section_id: str, current_user: CurrentUser, body: dict
):
    form = await _get_form(form_id, current_user)
    _assert_owner(form, current_user)

    section = next((s for s in form.sections if s["section_id"] == section_id), None)
    if not section:
        raise NotFoundError("Section")

    question = _build_question(body, order=len(section["questions"]) + 1)
    section["questions"].append(question)
    form.updated_at = datetime.utcnow()
    await form.save()
    return {"success": True, "data": question}


@router.put("/forms/{form_id}/sections/{section_id}/questions/{question_id}", status_code=status.HTTP_200_OK)
async def update_question(
    form_id: str, section_id: str, question_id: str,
    current_user: CurrentUser, body: dict,
):
    form = await _get_form(form_id, current_user)
    _assert_owner(form, current_user)

    for section in form.sections:
        if section["section_id"] == section_id:
            for q in section["questions"]:
                if q["question_id"] == question_id:
                    _merge_question(q, body)
                    form.updated_at = datetime.utcnow()
                    await form.save()
                    return {"success": True, "data": q}
            raise NotFoundError("Question")
    raise NotFoundError("Section")


@router.delete("/forms/{form_id}/sections/{section_id}/questions/{question_id}", status_code=status.HTTP_200_OK)
async def delete_question(
    form_id: str, section_id: str, question_id: str, current_user: CurrentUser
):
    form = await _get_form(form_id, current_user)
    _assert_owner(form, current_user)

    for section in form.sections:
        if section["section_id"] == section_id:
            section["questions"] = [
                q for q in section["questions"] if q["question_id"] != question_id
            ]
            form.updated_at = datetime.utcnow()
            await form.save()
            return {"success": True, "message": "Question deleted"}
    raise NotFoundError("Section")


@router.post("/forms/{form_id}/sections/{section_id}/questions/reorder", status_code=status.HTTP_200_OK)
async def reorder_questions(
    form_id: str, section_id: str, current_user: CurrentUser, body: dict
):
    """body: {order: ["q_id_1", "q_id_2", ...]}"""
    form = await _get_form(form_id, current_user)
    _assert_owner(form, current_user)

    for section in form.sections:
        if section["section_id"] == section_id:
            order_map = {qid: idx for idx, qid in enumerate(body.get("order", []))}
            for q in section["questions"]:
                q["order"] = order_map.get(q["question_id"], q["order"])
            section["questions"].sort(key=lambda q: q["order"])
            break

    form.updated_at = datetime.utcnow()
    await form.save()
    return {"success": True, "message": "Questions reordered"}


# ── Publish & Preview ─────────────────────────────────────────────────────────

@router.get("/forms/{form_id}/preview", status_code=status.HTTP_200_OK)
async def preview_form(form_id: str, current_user: CurrentUser):
    """Returns the form exactly as a respondent would see it."""
    form = await _get_form(form_id, current_user)
    total_questions = sum(len(s.get("questions", [])) for s in form.sections)
    return {
        "success": True,
        "data": {
            "form_id": str(form.id),
            "name": form.name,
            "description": form.description,
            "sections": form.sections,
            "settings": form.settings,
            "meta": {
                "total_sections": len(form.sections),
                "total_questions": total_questions,
                "estimated_minutes": max(1, total_questions // 3),
            },
        },
    }


@router.post("/forms/{form_id}/publish", status_code=status.HTTP_201_CREATED)
async def publish_form_as_campaign(form_id: str, current_user: FacultyUser, body: dict):
    """
    Publish a custom form as a feedback campaign.
    body: {title, academic_year, close_date, respondent_config, settings (override)}
    """
    form = await _get_form(form_id, current_user)

    if not form.sections or all(not s.get("questions") for s in form.sections):
        raise ValidationError("Form must have at least one question before publishing")

    from app.schemas.campaign import CampaignCreate

    campaign_body = CampaignCreate(
        title=body.get("title", form.name),
        description=body.get("description", form.description),
        feedback_type=FeedbackType.CUSTOM,
        template_id=str(form.id),
        academic_year=body["academic_year"],
        semester=body.get("semester"),
        close_date=body.get("close_date"),
        respondent_config=body.get("respondent_config", {"type": "student"}),
        settings={**form.settings, **(body.get("settings") or {})},
    )
    campaign = await campaign_service.create_campaign(campaign_body, current_user)

    return {
        "success": True,
        "message": "Form published as campaign",
        "data": {
            "campaign_id": str(campaign.id),
            "campaign_title": campaign.title,
            "status": campaign.status,
        },
    }


# ── Template Management ────────────────────────────────────────────────────────

@router.post("/templates", status_code=status.HTTP_201_CREATED)
async def save_form_as_template(form_id: str, current_user: FacultyUser, body: dict):
    """Save a custom form as a reusable template (accessible institution-wide)."""
    form = await _get_form(form_id, current_user)

    import copy
    cloned_sections = copy.deepcopy(form.sections)
    for s in cloned_sections:
        s["section_id"] = str(uuid.uuid4())
        for q in s.get("questions", []):
            q["question_id"] = str(uuid.uuid4())

    template = FeedbackTemplate(
        institution_id=current_user.institution_id,
        department_id=body.get("department_id", form.department_id),
        name=body.get("name", f"Template: {form.name}"),
        description=body.get("description", form.description),
        feedback_type=FeedbackType.CUSTOM,
        sections=cloned_sections,
        settings=dict(form.settings),
        created_by=str(current_user.id),
    )
    await template.insert()

    return {
        "success": True,
        "message": "Saved as template",
        "data": {"template_id": str(template.id), "name": template.name},
    }


# ── Question Bank ──────────────────────────────────────────────────────────────

@router.get("/question-bank", status_code=status.HTTP_200_OK)
async def get_question_bank(
    current_user: CurrentUser,
    category: Optional[str] = None,
):
    """Pre-built questions organised by category for drag-and-drop use."""
    bank = _build_question_bank()
    if category:
        bank = {k: v for k, v in bank.items() if k.lower() == category.lower()}
    return {"success": True, "data": bank}


# ── Settings Update ────────────────────────────────────────────────────────────

@router.put("/forms/{form_id}/settings", status_code=status.HTTP_200_OK)
async def update_form_settings(form_id: str, current_user: CurrentUser, body: dict):
    form = await _get_form(form_id, current_user)
    _assert_owner(form, current_user)
    form.settings = {**form.settings, **body}
    form.updated_at = datetime.utcnow()
    await form.save()
    return {"success": True, "message": "Settings updated", "data": form.settings}


# ── Private helpers ────────────────────────────────────────────────────────────

async def _get_form(form_id: str, current_user) -> FeedbackTemplate:
    from bson import ObjectId
    form = await FeedbackTemplate.get(ObjectId(form_id))
    if not form or form.is_deleted:
        raise NotFoundError("Form")
    return form


def _assert_owner(form: FeedbackTemplate, user) -> None:
    if user.role in (UserRole.SUPER_ADMIN, UserRole.INSTITUTION_ADMIN):
        return
    if form.created_by != str(user.id) and form.institution_id != user.institution_id:
        raise InsufficientPermissionsError("edit this form")


def _build_question(body: dict, order: int = 1) -> dict:
    q_type = body.get("type", "text_short")
    q: dict[str, Any] = {
        "question_id": str(uuid.uuid4()),
        "order": body.get("order", order),
        "type": q_type,
        "text": body.get("text", "New Question"),
        "help_text": body.get("help_text"),
        "is_required": body.get("is_required", True),
        "is_co_mapped": False,
        "is_po_mapped": False,
    }
    if q_type == "rating_scale":
        q["scale"] = body.get("scale") or {"min": 1, "max": 5, "labels": ["1", "2", "3", "4", "5"]}
    elif q_type == "likert":
        q["scale"] = body.get("scale") or {
            "min": 1, "max": 5,
            "labels": ["Strongly Disagree", "Disagree", "Neutral", "Agree", "Strongly Agree"],
        }
    elif q_type in ("mcq_single", "mcq_multiple", "dropdown"):
        q["options"] = body.get("options") or [
            {"option_id": str(uuid.uuid4()), "text": "Option 1", "value": "1"},
            {"option_id": str(uuid.uuid4()), "text": "Option 2", "value": "2"},
        ]
    elif q_type == "matrix_rating":
        q["matrix_rows"] = body.get("matrix_rows") or ["Row 1", "Row 2"]
        q["matrix_columns"] = body.get("matrix_columns") or ["1", "2", "3", "4", "5"]
    if body.get("show_if"):
        q["show_if"] = body["show_if"]
    return q


def _merge_question(q: dict, body: dict) -> None:
    for key in ("text", "help_text", "is_required", "scale", "options",
                "matrix_rows", "matrix_columns", "show_if", "order"):
        if key in body:
            q[key] = body[key]


def _normalize_sections(raw_sections: list) -> list[dict]:
    normalized = []
    for i, s in enumerate(raw_sections):
        section_data = s if isinstance(s, dict) else {}
        section = {
            "section_id": section_data.get("section_id") or str(uuid.uuid4()),
            "order": section_data.get("order", i + 1),
            "title": section_data.get("title", f"Section {i + 1}"),
            "description": section_data.get("description", ""),
            "is_co_section": False,
            "is_po_section": False,
            "questions": [],
        }
        for j, q in enumerate(section_data.get("questions", [])):
            section["questions"].append(_build_question(q, order=j + 1))
        normalized.append(section)
    return normalized


def _blank_section() -> dict:
    return {
        "section_id": str(uuid.uuid4()),
        "order": 1,
        "title": "Section 1",
        "description": "",
        "is_co_section": False,
        "is_po_section": False,
        "questions": [],
    }


def _form_to_dict(f: FeedbackTemplate) -> dict:
    total_q = sum(len(s.get("questions", [])) for s in f.sections)
    return {
        "id": str(f.id),
        "name": f.name,
        "description": f.description,
        "feedback_type": f.feedback_type,
        "sections": f.sections,
        "settings": f.settings,
        "total_sections": len(f.sections),
        "total_questions": total_q,
        "is_active": f.is_active,
        "created_by": f.created_by,
        "created_at": f.created_at.isoformat(),
        "updated_at": f.updated_at.isoformat(),
    }


def _build_question_bank() -> dict:
    return {
        "Teaching & Learning": [
            {"type": "rating_scale", "text": "The faculty explained concepts clearly", "scale": {"min": 1, "max": 5}},
            {"type": "rating_scale", "text": "The teaching methodology was effective", "scale": {"min": 1, "max": 5}},
            {"type": "rating_scale", "text": "Faculty was available for doubt clarification", "scale": {"min": 1, "max": 5}},
            {"type": "likert", "text": "I would recommend this faculty to my peers"},
        ],
        "Curriculum": [
            {"type": "rating_scale", "text": "The curriculum content is relevant to industry", "scale": {"min": 1, "max": 5}},
            {"type": "rating_scale", "text": "The course load is manageable", "scale": {"min": 1, "max": 5}},
            {"type": "mcq_single", "text": "How would you rate the difficulty level?",
             "options": [{"text": "Too Easy"}, {"text": "Appropriate"}, {"text": "Too Difficult"}]},
            {"type": "text_long", "text": "Suggest topics that should be added to the curriculum"},
        ],
        "Infrastructure": [
            {"type": "rating_scale", "text": "Classroom facilities and seating", "scale": {"min": 1, "max": 5}},
            {"type": "rating_scale", "text": "Laboratory equipment quality", "scale": {"min": 1, "max": 5}},
            {"type": "rating_scale", "text": "Wi-Fi / internet availability", "scale": {"min": 1, "max": 5}},
            {"type": "yes_no", "text": "Are the facilities adequate for your learning needs?"},
        ],
        "Satisfaction": [
            {"type": "rating_scale", "text": "Overall satisfaction with the program", "scale": {"min": 1, "max": 10}},
            {"type": "yes_no", "text": "Would you recommend this institution to others?"},
            {"type": "rating_scale", "text": "Net Promoter Score (0-10)", "scale": {"min": 0, "max": 10}},
            {"type": "text_long", "text": "What is the most valuable thing you gained from this program?"},
        ],
        "Program Outcomes": [
            {"type": "rating_scale", "text": "Engineering knowledge and application (PO1)", "scale": {"min": 1, "max": 5}},
            {"type": "rating_scale", "text": "Problem analysis and design (PO2-PO3)", "scale": {"min": 1, "max": 5}},
            {"type": "rating_scale", "text": "Ethics and professional conduct (PO8)", "scale": {"min": 1, "max": 5}},
            {"type": "rating_scale", "text": "Communication and teamwork skills (PO9-PO10)", "scale": {"min": 1, "max": 5}},
        ],
        "Events": [
            {"type": "rating_scale", "text": "Overall event experience", "scale": {"min": 1, "max": 5}},
            {"type": "rating_scale", "text": "Content relevance and quality", "scale": {"min": 1, "max": 5}},
            {"type": "rating_scale", "text": "Speaker / presenter effectiveness", "scale": {"min": 1, "max": 5}},
            {"type": "yes_no", "text": "Would you attend similar events in the future?"},
            {"type": "text_short", "text": "One word that describes this event"},
        ],
    }
