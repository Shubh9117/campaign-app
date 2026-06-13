from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class AnswerSchema(BaseModel):
    question_id: str
    section_id: str
    question_type: str
    value_number: Optional[float] = None
    value_string: Optional[str] = None
    value_array: list[str] = Field(default_factory=list)
    value_matrix: list[dict] = Field(default_factory=list)
    co_id: Optional[str] = None
    po_id: Optional[str] = None
    pso_id: Optional[str] = None


class FeedbackSubmitRequest(BaseModel):
    answers: list[AnswerSchema]
    is_anonymous: bool = False
    completion_time_seconds: Optional[int] = None


class PublicFormResponse(BaseModel):
    token: str
    campaign_title: str
    campaign_description: Optional[str]
    feedback_type: str
    sections: list[dict]
    settings: dict
    respondent_name: str
    is_anonymous_allowed: bool


class SubmissionConfirmation(BaseModel):
    message: str = "Thank you for your feedback!"
    submitted_at: datetime
    campaign_title: str
