from datetime import datetime
from enum import Enum
from typing import Optional

from beanie import Document
from pydantic import Field
from pymongo import IndexModel, ASCENDING

from app.models.feedback_template import FeedbackType


class CampaignStatus(str, Enum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    ACTIVE = "active"
    PAUSED = "paused"
    CLOSED = "closed"
    ARCHIVED = "archived"


class DistributionStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class RespondentType(str, Enum):
    STUDENT = "student"
    ALUMNI = "alumni"
    FACULTY = "faculty"
    RECRUITER = "recruiter"
    PARENT = "parent"
    EXTERNAL = "external"
    MIXED = "mixed"


class FeedbackCampaign(Document):
    institution_id: str
    department_id: str

    title: str
    description: Optional[str] = None
    feedback_type: FeedbackType
    template_id: str

    academic_year: str
    semester: Optional[int] = None

    subject_id: Optional[str] = None
    program_id: Optional[str] = None
    event_id: Optional[str] = None

    resolved_sections: list[dict] = Field(default_factory=list)

    respondent_config: dict = Field(default_factory=lambda: {
        "type": "student",
        "filter": {},
        "total_invited": 0,
        "manual_respondents": [],
    })

    status: CampaignStatus = CampaignStatus.DRAFT

    scheduled_start: Optional[datetime] = None
    actual_start: Optional[datetime] = None
    close_date: Optional[datetime] = None
    actual_close: Optional[datetime] = None

    distribution_status: DistributionStatus = DistributionStatus.PENDING
    distribution_completed_at: Optional[datetime] = None

    stats: dict = Field(default_factory=lambda: {
        "total_invited": 0,
        "total_responses": 0,
        "response_rate": 0.0,
        "last_response_at": None,
        "avg_completion_time_seconds": 0,
    })

    settings: dict = Field(default_factory=dict)

    notification_config: dict = Field(default_factory=lambda: {
        "send_initial": True,
        "reminders_sent": [],
        "last_reminder_at": None,
    })

    created_by: str
    is_deleted: bool = False

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "feedback_campaigns"
        indexes = [
            IndexModel([
                ("department_id", ASCENDING),
                ("feedback_type", ASCENDING),
                ("academic_year", ASCENDING),
                ("status", ASCENDING),
            ]),
            IndexModel([("subject_id", ASCENDING), ("academic_year", ASCENDING)]),
            IndexModel([("program_id", ASCENDING), ("academic_year", ASCENDING)]),
            IndexModel([("status", ASCENDING), ("close_date", ASCENDING)]),
            IndexModel([("created_by", ASCENDING)]),
        ]
