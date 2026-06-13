from datetime import datetime
from enum import Enum
from typing import Optional

from beanie import Document
from pydantic import Field
from pymongo import IndexModel, ASCENDING


class ReportType(str, Enum):
    CAMPAIGN_SUMMARY = "campaign_summary"
    CO_ATTAINMENT = "co_attainment"
    PO_ATTAINMENT = "po_attainment"
    NBA_SAR = "nba_sar"
    NAAC_SSR = "naac_ssr"
    DEPARTMENT_SUMMARY = "department_summary"
    CUSTOM = "custom"


class ReportFormat(str, Enum):
    PDF = "pdf"
    EXCEL = "excel"


class ReportCache(Document):
    institution_id: str
    department_id: Optional[str] = None
    program_id: Optional[str] = None
    campaign_id: Optional[str] = None

    report_type: ReportType
    report_format: ReportFormat

    academic_year: Optional[str] = None
    parameters: dict = Field(default_factory=dict)

    file_path: str
    file_size_bytes: int = 0

    generated_by: str
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    is_valid: bool = True
    expires_at: Optional[datetime] = None

    class Settings:
        name = "report_cache"
        indexes = [
            IndexModel([("institution_id", ASCENDING), ("report_type", ASCENDING), ("academic_year", ASCENDING)]),
        ]
