from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.models.feedback_campaign import CampaignStatus
from app.models.feedback_template import FeedbackType


class CampaignCreate(BaseModel):
    title: str
    description: Optional[str] = None
    feedback_type: FeedbackType
    template_id: str
    academic_year: str
    semester: Optional[int] = None
    subject_id: Optional[str] = None
    program_id: Optional[str] = None
    event_id: Optional[str] = None
    respondent_config: dict = Field(default_factory=dict)
    settings: dict = Field(default_factory=dict)
    scheduled_start: Optional[datetime] = None
    close_date: Optional[datetime] = None


class CampaignUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    close_date: Optional[datetime] = None
    settings: Optional[dict] = None
    respondent_config: Optional[dict] = None


class CampaignResponse(BaseModel):
    id: str
    title: str
    description: Optional[str]
    feedback_type: FeedbackType
    template_id: str
    academic_year: str
    semester: Optional[int]
    subject_id: Optional[str]
    program_id: Optional[str]
    status: CampaignStatus
    stats: dict
    created_by: str
    created_at: datetime
    close_date: Optional[datetime]
    scheduled_start: Optional[datetime]


class DistributeRequest(BaseModel):
    send_email: bool = True
    custom_subject: Optional[str] = None
    custom_message: Optional[str] = None


class AddRespondentsRequest(BaseModel):
    respondents: list[dict]


class ReminderRequest(BaseModel):
    custom_subject: Optional[str] = None
    custom_message: Optional[str] = None
