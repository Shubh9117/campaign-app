from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field

from app.models.feedback_template import FeedbackType


class QuestionSchema(BaseModel):
    question_id: str
    order: int
    type: str
    text: str
    help_text: Optional[str] = None
    is_required: bool = True
    scale: Optional[dict] = None
    options: list[dict] = Field(default_factory=list)
    matrix_rows: list[str] = Field(default_factory=list)
    matrix_columns: list[str] = Field(default_factory=list)
    is_co_mapped: bool = False
    is_po_mapped: bool = False
    show_if: Optional[dict] = None


class SectionSchema(BaseModel):
    section_id: str
    order: int
    title: str
    description: Optional[str] = None
    is_co_section: bool = False
    is_po_section: bool = False
    questions: list[QuestionSchema] = Field(default_factory=list)


class TemplateCreate(BaseModel):
    name: str
    description: Optional[str] = None
    feedback_type: FeedbackType
    sections: list[SectionSchema]
    settings: dict = Field(default_factory=dict)
    department_id: Optional[str] = None


class TemplateUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    sections: Optional[list[SectionSchema]] = None
    settings: Optional[dict] = None


class TemplateResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    feedback_type: FeedbackType
    sections: list[dict]
    settings: dict
    is_system_template: bool
    is_active: bool
    created_by: str
    created_at: datetime
