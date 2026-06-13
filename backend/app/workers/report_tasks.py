import asyncio
import logging
from datetime import datetime
from pathlib import Path

from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=2)
def generate_campaign_report_async(self, campaign_id: str, report_format: str, generated_by: str):
    """
    Background Celery task to generate PDF/Excel reports asynchronously.
    Updates the ReportCache record when complete.
    """
    try:
        asyncio.run(_generate_report(campaign_id, report_format, generated_by))
    except Exception as exc:
        logger.error(f"Report generation failed: {exc}", exc_info=True)
        raise self.retry(exc=exc, countdown=30)


async def _generate_report(campaign_id: str, report_format: str, generated_by: str) -> None:
    """
    Async implementation of report generation for Celery worker.
    Generates the file and updates the ReportCache placeholder record.
    """
    from app.core.database import init_db
    from app.core.config import settings

    await init_db()

    logger.info(f"Async generating {report_format} report for campaign {campaign_id}")

    try:
        from app.models.feedback_campaign import FeedbackCampaign
        from app.models.report_cache import ReportCache, ReportFormat, ReportType
        from bson import ObjectId

        # Find the placeholder record created during initial request
        placeholder = await ReportCache.find_one(
            {
                "campaign_id": campaign_id,
                "report_format": report_format,
                "generated_by": generated_by,
                "is_valid": False,
            }
        )

        campaign = await FeedbackCampaign.get(ObjectId(campaign_id))
        if not campaign:
            logger.error(f"Campaign {campaign_id} not found in async report task")
            return

        # Generate the actual file
        institution_config = {
            "name": "Institution",
            "address": "",
            "logo_url": "",
            "accreditation": {},
        }

        try:
            from app.models.system_config import SystemConfig  # type: ignore
            config = await SystemConfig.find_one({"institution_id": campaign.institution_id})
            if config:
                institution_config = {
                    "name": getattr(config, "institution_name", "Institution"),
                    "address": getattr(config, "address", ""),
                    "logo_url": getattr(config, "logo_url", ""),
                    "accreditation": getattr(config, "accreditation_info", {}),
                }
        except Exception:
            pass

        if report_format == "pdf":
            from app.reports.pdf_generator import generate_campaign_pdf
            file_path = await generate_campaign_pdf(campaign_id, institution_config)
        elif report_format == "excel":
            from app.reports.excel_generator import generate_campaign_excel
            file_path = await generate_campaign_excel(campaign_id)
        else:
            logger.error(f"Unknown report format: {report_format}")
            return

        file_size = file_path.stat().st_size if file_path.exists() else 0

        # Update placeholder or create a new record
        if placeholder:
            placeholder.file_path = str(file_path)
            placeholder.file_size_bytes = file_size
            placeholder.is_valid = True
            placeholder.generated_at = datetime.utcnow()
            await placeholder.save()
            logger.info(f"Report placeholder updated: {report_format} for campaign {campaign_id}")
        else:
            from datetime import timedelta
            record = ReportCache(
                institution_id=campaign.institution_id,
                department_id=campaign.department_id,
                campaign_id=campaign_id,
                report_type=ReportType.CAMPAIGN_SUMMARY,
                report_format=ReportFormat(report_format),
                academic_year=campaign.academic_year,
                parameters={"campaign_id": campaign_id},
                file_path=str(file_path),
                file_size_bytes=file_size,
                generated_by=generated_by,
                generated_at=datetime.utcnow(),
                is_valid=True,
                expires_at=datetime.utcnow() + timedelta(days=7),
            )
            await record.insert()
            logger.info(f"New report record created: {report_format} for campaign {campaign_id}")

    except Exception as exc:
        logger.error(f"Async report generation error for {campaign_id}: {exc}", exc_info=True)
        raise
