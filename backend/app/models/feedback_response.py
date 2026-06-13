from datetime import datetime
from enum import Enum
from typing import Optional

from beanie import Document
from pydantic import Field
from pymongo import IndexModel, ASCENDING, DESCENDING


class ResponseStatus(str, Enum):
    COMPLETE = "complete"
    PARTIAL = "partial"
    VOID = "void"


class FeedbackResponse(Document):
    campaign_id: str
    token_id: str
    institution_id: str

    respondent_id: Optional[str] = None
    respondent_type: str
    is_anonymous: bool = False

    submitted_at: datetime = Field(default_factory=datetime.utcnow)
    submission_ip: Optional[str] = None
    user_agent: Optional[str] = None
    completion_time_seconds: Optional[int] = None

    answers: list[dict] = Field(default_factory=list)

    co_scores: list[dict] = Field(default_factory=list)
    po_scores: list[dict] = Field(default_factory=list)
    pso_scores: list[dict] = Field(default_factory=list)

    status: ResponseStatus = ResponseStatus.COMPLETE

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "feedback_responses"
        indexes = [
            IndexModel([("campaign_id", ASCENDING), ("submitted_at", DESCENDING)]),
            IndexModel([("campaign_id", ASCENDING), ("respondent_id", ASCENDING)]),
            IndexModel([("token_id", ASCENDING)], unique=True),
        ]
