from datetime import datetime

from fastapi import APIRouter, status

from app.core.dependencies import AdminUser, IQACUser
from app.core.exceptions import http_not_found
from app.models.system_config import SystemConfig
from app.services.email_service import test_smtp_connection

router = APIRouter(prefix="/config", tags=["System Configuration"])


async def _get_or_create_config(institution_id: str) -> SystemConfig:
    config = await SystemConfig.find_one({"institution_id": institution_id})
    if not config:
        config = SystemConfig(institution_id=institution_id)
        await config.insert()
    return config


@router.get("", status_code=status.HTTP_200_OK)
async def get_config(current_user: IQACUser):
    config = await _get_or_create_config(current_user.institution_id)
    data = config.model_dump(exclude={"smtp": {"password": ...}, "ai": {"api_key": ...}})
    return {"success": True, "data": {**data, "id": str(config.id)}}


@router.put("/attainment", status_code=status.HTTP_200_OK)
async def update_attainment_config(current_user: IQACUser, body: dict):
    config = await _get_or_create_config(current_user.institution_id)
    config.attainment.update(body)
    config.updated_by = str(current_user.id)
    config.updated_at = datetime.utcnow()
    await config.save()
    return {"success": True, "message": "Attainment settings updated", "data": config.attainment}


@router.put("/smtp", status_code=status.HTTP_200_OK)
async def update_smtp_config(current_user: AdminUser, body: dict):
    config = await _get_or_create_config(current_user.institution_id)
    config.smtp.update(body)
    config.updated_by = str(current_user.id)
    config.updated_at = datetime.utcnow()
    await config.save()
    return {"success": True, "message": "SMTP settings updated"}


@router.post("/smtp/test", status_code=status.HTTP_200_OK)
async def test_smtp(current_user: AdminUser):
    result = await test_smtp_connection()
    return result


@router.put("/ai", status_code=status.HTTP_200_OK)
async def update_ai_config(current_user: AdminUser, body: dict):
    config = await _get_or_create_config(current_user.institution_id)
    config.ai.update(body)
    config.updated_by = str(current_user.id)
    config.updated_at = datetime.utcnow()
    await config.save()
    return {"success": True, "message": "AI settings updated"}


@router.put("/report", status_code=status.HTTP_200_OK)
async def update_report_config(current_user: IQACUser, body: dict):
    config = await _get_or_create_config(current_user.institution_id)
    config.report.update(body)
    config.updated_by = str(current_user.id)
    config.updated_at = datetime.utcnow()
    await config.save()
    return {"success": True, "message": "Report settings updated", "data": config.report}


@router.get("/academic-years", status_code=status.HTTP_200_OK)
async def get_academic_years(current_user: IQACUser):
    from app.models.feedback_campaign import FeedbackCampaign
    pipeline = [
        {"$match": {"institution_id": current_user.institution_id}},
        {"$group": {"_id": "$academic_year"}},
        {"$sort": {"_id": -1}},
        {"$limit": 10},
    ]
    result = await FeedbackCampaign.aggregate(pipeline).to_list()
    years = [r["_id"] for r in result if r.get("_id")]

    current_year = datetime.utcnow().year
    default_years = [f"{y}-{str(y + 1)[-2:]}" for y in range(current_year, current_year - 5, -1)]
    all_years = list(dict.fromkeys(years + default_years))[:10]
    return {"success": True, "data": all_years}
