from datetime import datetime
from typing import Optional

from beanie import Document
from pydantic import Field
from pymongo import IndexModel, ASCENDING


class AIInsightsCache(Document):
    campaign_id: str
    institution_id: str

    provider: str
    model: str

    insights: dict = Field(default_factory=dict)
    raw_response: Optional[str] = None

    generated_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: datetime

    class Settings:
        name = "ai_insights_cache"
        indexes = [
            IndexModel([("campaign_id", ASCENDING)], unique=True),
        ]
