from datetime import datetime
from typing import Optional

from beanie import Document
from pydantic import Field
from pymongo import IndexModel, ASCENDING


class SystemConfig(Document):
    institution_id: str

    attainment: dict = Field(default_factory=lambda: {
        "direct_weight": 0.8,
        "indirect_weight": 0.2,
        "target_percentage": 60.0,
        "scale_mapping": {
            "scale_5_target": 3.0,
            "scale_10_target": 6.0,
        },
    })

    smtp: dict = Field(default_factory=lambda: {
        "host": "",
        "port": 587,
        "username": "",
        "password": "",
        "use_tls": True,
        "from_email": "",
        "from_name": "AccrediFlow",
    })

    token: dict = Field(default_factory=lambda: {
        "expiry_days_student": 30,
        "expiry_days_alumni": 60,
        "expiry_days_external": 90,
    })

    ai: dict = Field(default_factory=lambda: {
        "provider": "disabled",
        "api_key": "",
        "model": "",
        "max_tokens": 1000,
    })

    report: dict = Field(default_factory=lambda: {
        "institution_name": "",
        "institution_logo_url": "",
        "institution_address": "",
        "report_footer": "",
        "nba_accreditation_number": "",
        "naac_grade": "",
    })

    updated_by: Optional[str] = None
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "system_config"
        indexes = [
            IndexModel([("institution_id", ASCENDING)], unique=True),
        ]
