import uuid
from datetime import datetime
from typing import Optional

import structlog
from bson import ObjectId

from app.core.exceptions import NotFoundError, InsufficientPermissionsError
from app.models.feedback_template import FeedbackTemplate, FeedbackType
from app.models.user import User, UserRole
from app.schemas.template import TemplateCreate, TemplateUpdate

logger = structlog.get_logger()


def _new_id() -> str:
    return str(uuid.uuid4())


async def get_template(template_id: str) -> FeedbackTemplate:
    template = await FeedbackTemplate.get(ObjectId(template_id))
    if not template or template.is_deleted:
        raise NotFoundError("Template")
    return template


async def list_templates(
    institution_id: str,
    department_id: Optional[str] = None,
    feedback_type: Optional[FeedbackType] = None,
    include_system: bool = True,
    page: int = 1,
    per_page: int = 20,
) -> tuple[list[FeedbackTemplate], int]:
    query: dict = {"is_deleted": False, "is_active": True}

    if include_system:
        query["$or"] = [
            {"institution_id": institution_id},
            {"is_system_template": True},
        ]
    else:
        query["institution_id"] = institution_id

    if department_id:
        query["department_id"] = department_id
    if feedback_type:
        query["feedback_type"] = feedback_type

    skip = (page - 1) * per_page
    total = await FeedbackTemplate.find(query).count()
    items = await FeedbackTemplate.find(query).skip(skip).limit(per_page).to_list()
    return items, total


async def create_template(
    body: TemplateCreate,
    created_by: str,
    institution_id: str,
) -> FeedbackTemplate:
    sections_data = []
    for section in body.sections:
        section_dict = section.model_dump()
        # Ensure all question/section IDs are set
        if not section_dict.get("section_id"):
            section_dict["section_id"] = _new_id()
        for q in section_dict.get("questions", []):
            if not q.get("question_id"):
                q["question_id"] = _new_id()
        sections_data.append(section_dict)

    default_settings = {
        "allow_anonymous": False,
        "show_progress_bar": True,
        "one_time_submission": True,
        "token_expiry_days": 30,
        "send_confirmation_email": True,
        "enable_reminders": True,
        "reminder_days": [3, 7, 14],
        "min_responses_for_report": 10,
    }
    merged_settings = {**default_settings, **(body.settings or {})}

    template = FeedbackTemplate(
        institution_id=institution_id,
        department_id=body.department_id,
        name=body.name,
        description=body.description,
        feedback_type=body.feedback_type,
        sections=sections_data,
        settings=merged_settings,
        created_by=created_by,
    )
    await template.insert()
    logger.info("template_created", template_id=str(template.id), type=body.feedback_type)
    return template


async def update_template(
    template_id: str,
    body: TemplateUpdate,
    current_user: User,
) -> FeedbackTemplate:
    template = await get_template(template_id)

    if template.is_system_template:
        raise InsufficientPermissionsError("edit system templates")

    if (
        template.created_by != str(current_user.id)
        and current_user.role not in (UserRole.SUPER_ADMIN, UserRole.INSTITUTION_ADMIN)
    ):
        raise InsufficientPermissionsError("edit this template")

    update_data = body.model_dump(exclude_none=True)
    if "sections" in update_data:
        sections_data = []
        for section in update_data["sections"]:
            s = section if isinstance(section, dict) else section.model_dump()
            if not s.get("section_id"):
                s["section_id"] = _new_id()
            for q in s.get("questions", []):
                if not q.get("question_id"):
                    q["question_id"] = _new_id()
            sections_data.append(s)
        update_data["sections"] = sections_data

    for key, value in update_data.items():
        setattr(template, key, value)
    template.updated_at = datetime.utcnow()
    await template.save()
    return template


async def clone_template(
    template_id: str,
    new_name: str,
    created_by: str,
    institution_id: str,
    department_id: Optional[str] = None,
) -> FeedbackTemplate:
    source = await get_template(template_id)

    import copy
    cloned_sections = copy.deepcopy(source.sections)
    for section in cloned_sections:
        section["section_id"] = _new_id()
        for q in section.get("questions", []):
            q["question_id"] = _new_id()

    clone = FeedbackTemplate(
        institution_id=institution_id,
        department_id=department_id,
        name=new_name,
        description=f"Cloned from: {source.name}",
        feedback_type=source.feedback_type,
        sections=cloned_sections,
        settings=dict(source.settings),
        is_system_template=False,
        created_by=created_by,
    )
    await clone.insert()
    return clone


async def delete_template(template_id: str, current_user: User) -> None:
    template = await get_template(template_id)
    if template.is_system_template:
        raise InsufficientPermissionsError("delete system templates")
    if (
        template.created_by != str(current_user.id)
        and current_user.role not in (UserRole.SUPER_ADMIN, UserRole.INSTITUTION_ADMIN)
    ):
        raise InsufficientPermissionsError("delete this template")
    template.is_deleted = True
    template.updated_at = datetime.utcnow()
    await template.save()


async def seed_system_templates(institution_id: str) -> None:
    """Seed NBA/NAAC standard system templates on first setup."""
    existing = await FeedbackTemplate.find_one(
        {"is_system_template": True, "institution_id": institution_id}
    )
    if existing:
        return

    templates_data = _get_system_templates_data(institution_id)
    for data in templates_data:
        t = FeedbackTemplate(**data)
        await t.insert()
    logger.info("system_templates_seeded", institution_id=institution_id)


def _get_system_templates_data(institution_id: str) -> list[dict]:
    base = {"institution_id": institution_id, "is_system_template": True, "created_by": "system"}

    return [
        {
            **base,
            "name": "CO Feedback — Standard (1-5 Scale)",
            "description": "Standard Course Outcome feedback for students. COs are fetched automatically.",
            "feedback_type": FeedbackType.CO_FEEDBACK,
            "sections": [
                {
                    "section_id": _new_id(),
                    "order": 1,
                    "title": "Course Outcome Rating",
                    "description": "Please rate how well each Course Outcome was achieved in this course.",
                    "is_co_section": True,
                    "is_po_section": False,
                    "questions": [],  # Populated dynamically per campaign
                },
                {
                    "section_id": _new_id(),
                    "order": 2,
                    "title": "Overall Course Feedback",
                    "description": "",
                    "is_co_section": False,
                    "is_po_section": False,
                    "questions": [
                        {
                            "question_id": _new_id(),
                            "order": 1,
                            "type": "rating_scale",
                            "text": "Overall, how would you rate this course?",
                            "is_required": True,
                            "scale": {"min": 1, "max": 5, "labels": ["Poor", "Below Average", "Average", "Good", "Excellent"]},
                        },
                        {
                            "question_id": _new_id(),
                            "order": 2,
                            "type": "text_long",
                            "text": "What aspects of the course could be improved?",
                            "is_required": False,
                        },
                    ],
                },
            ],
            "settings": {
                "allow_anonymous": False, "show_progress_bar": True,
                "one_time_submission": True, "token_expiry_days": 30,
                "enable_reminders": True, "reminder_days": [3, 7],
                "min_responses_for_report": 5,
            },
        },
        {
            **base,
            "name": "PO/PSO Feedback — Alumni Survey",
            "description": "Program Outcome assessment for alumni. POs fetched automatically.",
            "feedback_type": FeedbackType.ALUMNI_FEEDBACK,
            "sections": [
                {
                    "section_id": _new_id(), "order": 1,
                    "title": "Program Outcome Assessment",
                    "description": "Based on your professional experience, rate how well the program prepared you for each outcome.",
                    "is_co_section": False, "is_po_section": True,
                    "questions": [],
                },
                {
                    "section_id": _new_id(), "order": 2,
                    "title": "Program Satisfaction",
                    "is_co_section": False, "is_po_section": False,
                    "questions": [
                        {
                            "question_id": _new_id(), "order": 1,
                            "type": "rating_scale",
                            "text": "Overall satisfaction with the program",
                            "is_required": True,
                            "scale": {"min": 1, "max": 10, "labels": ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10"]},
                        },
                        {
                            "question_id": _new_id(), "order": 2,
                            "type": "text_long",
                            "text": "What skills from the program have been most valuable in your career?",
                            "is_required": False,
                        },
                        {
                            "question_id": _new_id(), "order": 3,
                            "type": "text_long",
                            "text": "What additional skills should the curriculum include?",
                            "is_required": False,
                        },
                    ],
                },
            ],
            "settings": {
                "allow_anonymous": True, "show_progress_bar": True,
                "one_time_submission": True, "token_expiry_days": 60,
                "enable_reminders": True, "reminder_days": [7, 21],
                "min_responses_for_report": 5,
            },
        },
        {
            **base,
            "name": "Exit Survey — Graduating Batch",
            "description": "Comprehensive exit survey for final year students covering all aspects of the program.",
            "feedback_type": FeedbackType.EXIT_SURVEY,
            "sections": [
                {
                    "section_id": _new_id(), "order": 1,
                    "title": "Program Outcomes — Self Assessment",
                    "description": "Rate your attainment of each Program Outcome.",
                    "is_co_section": False, "is_po_section": True,
                    "questions": [],
                },
                {
                    "section_id": _new_id(), "order": 2,
                    "title": "Curriculum & Teaching",
                    "is_co_section": False, "is_po_section": False,
                    "questions": [
                        {
                            "question_id": _new_id(), "order": 1,
                            "type": "matrix_rating",
                            "text": "Rate the following aspects of the program",
                            "is_required": True,
                            "matrix_rows": ["Curriculum relevance", "Teaching quality", "Practical exposure", "Industry linkage", "Research opportunities"],
                            "matrix_columns": ["1", "2", "3", "4", "5"],
                        },
                    ],
                },
                {
                    "section_id": _new_id(), "order": 3,
                    "title": "Infrastructure & Facilities",
                    "is_co_section": False, "is_po_section": False,
                    "questions": [
                        {
                            "question_id": _new_id(), "order": 1,
                            "type": "matrix_rating",
                            "text": "Rate the following facilities",
                            "is_required": True,
                            "matrix_rows": ["Classrooms", "Laboratories", "Library", "Sports & Extracurricular", "Hostel", "Canteen"],
                            "matrix_columns": ["1", "2", "3", "4", "5"],
                        },
                    ],
                },
                {
                    "section_id": _new_id(), "order": 4,
                    "title": "Overall Experience",
                    "is_co_section": False, "is_po_section": False,
                    "questions": [
                        {
                            "question_id": _new_id(), "order": 1,
                            "type": "rating_scale",
                            "text": "Overall satisfaction with the institution",
                            "is_required": True,
                            "scale": {"min": 1, "max": 10},
                        },
                        {
                            "question_id": _new_id(), "order": 2,
                            "type": "yes_no",
                            "text": "Would you recommend this institution to others?",
                            "is_required": True,
                        },
                        {
                            "question_id": _new_id(), "order": 3,
                            "type": "text_long",
                            "text": "Any suggestions for improvement",
                            "is_required": False,
                        },
                    ],
                },
            ],
            "settings": {
                "allow_anonymous": False, "show_progress_bar": True,
                "one_time_submission": True, "token_expiry_days": 30,
                "enable_reminders": True, "reminder_days": [3, 7, 14],
                "min_responses_for_report": 10,
            },
        },
    ]
