from datetime import datetime
from enum import Enum
from typing import Optional

from beanie import Document
from pydantic import Field
from pymongo import IndexModel, ASCENDING


class EmailCampaignType(str, Enum):
    INITIAL = "initial"
    REMINDER_1 = "reminder_1"
    REMINDER_2 = "reminder_2"
    REMINDER_3 = "reminder_3"
    THANK_YOU = "thank_you"
    CLOSED = "closed"


class EmailCampaignStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class EmailCampaign(Document):
    feedback_campaign_id: str
    institution_id: str

    type: EmailCampaignType

    subject: str
    body_html: str
    body_text: Optional[str] = None

    total_recipients: int = 0
    sent: int = 0
    delivered: int = 0
    opened: int = 0
    bounced: int = 0
    failed: int = 0

    status: EmailCampaignStatus = EmailCampaignStatus.PENDING
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    celery_task_id: Optional[str] = None

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "email_campaigns"
        indexes = [
            IndexModel([("feedback_campaign_id", ASCENDING), ("type", ASCENDING)]),
        ]
