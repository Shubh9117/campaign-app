from datetime import datetime
from enum import Enum
from typing import Any, Optional

from beanie import Document
from pydantic import Field
from pymongo import IndexModel, ASCENDING


class FeedbackType(str, Enum):
    CO_FEEDBACK = "co_feedback"
    PO_FEEDBACK = "po_feedback"
    PSO_FEEDBACK = "pso_feedback"
    ALUMNI_FEEDBACK = "alumni_feedback"
    RECRUITER_FEEDBACK = "recruiter_feedback"
    PARENT_FEEDBACK = "parent_feedback"
    FACULTY_FEEDBACK = "faculty_feedback"
    EXIT_SURVEY = "exit_survey"
    CURRICULUM_FEEDBACK = "curriculum_feedback"
    EVENT_FEEDBACK = "event_feedback"
    INFRASTRUCTURE_FEEDBACK = "infrastructure_feedback"
    LIBRARY_FEEDBACK = "library_feedback"
    ICT_FEEDBACK = "ict_feedback"
    PLACEMENT_FEEDBACK = "placement_feedback"
    MENTORING_FEEDBACK = "mentoring_feedback"
    CUSTOM = "custom"


class QuestionType(str, Enum):
    RATING_SCALE = "rating_scale"
    LIKERT = "likert"
    MCQ_SINGLE = "mcq_single"
    MCQ_MULTIPLE = "mcq_multiple"
    TEXT_SHORT = "text_short"
    TEXT_LONG = "text_long"
    YES_NO = "yes_no"
    MATRIX_RATING = "matrix_rating"
    DROPDOWN = "dropdown"
    DATE = "date"


class FeedbackTemplate(Document):
    institution_id: str
    department_id: Optional[str] = None

    name: str
    description: Optional[str] = None
    feedback_type: FeedbackType

    sections: list[dict] = Field(default_factory=list)

    settings: dict = Field(default_factory=lambda: {
        "allow_anonymous": False,
        "show_progress_bar": True,
        "one_time_submission": True,
        "token_expiry_days": 30,
        "send_confirmation_email": True,
        "enable_reminders": True,
        "reminder_days": [3, 7, 14],
        "min_responses_for_report": 10,
    })

    is_system_template: bool = False
    is_active: bool = True
    is_deleted: bool = False

    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "feedback_templates"
        indexes = [
            IndexModel([("institution_id", ASCENDING), ("feedback_type", ASCENDING)]),
            IndexModel([("department_id", ASCENDING)]),
        ]
