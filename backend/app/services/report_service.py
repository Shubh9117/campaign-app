"""
Report Service — Orchestrates report generation for AccrediFlow.

Coordinates PDF and Excel generation, caches results in ReportCache,
and provides listing/retrieval functions. Heavy reports are offloaded
to the Celery task queue.
"""
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Optional

import structlog
from bson import ObjectId

from app.core.config import settings
from app.models.report_cache import ReportCache, ReportFormat, ReportType

logger = structlog.get_logger()

_REPORTS_DIR = Path(settings.UPLOAD_DIR) / "reports"

# Approximate file-size threshold in bytes above which we offload to Celery
_ASYNC_THRESHOLD_BYTES = 0  # Always try sync first; Celery used on explicit async flag


# ── Generate Report ────────────────────────────────────────────────────────────

async def generate_report(
    report_type: str,
    params: dict[str, Any],
    generated_by: str,
    report_format: str = "pdf",
    use_async: bool = False,
) -> ReportCache:
    """
    Orchestrate report generation.

    For heavy reports (use_async=True), dispatches to Celery task and
    returns a pending ReportCache record. Otherwise generates synchronously.

    Args:
        report_type:    One of ReportType enum values (e.g. 'campaign_summary').
        params:         Dict of parameters (campaign_id, program_id, etc.).
        generated_by:   User ID of the requester.
        report_format:  'pdf' or 'excel'.
        use_async:      If True, offload to Celery (returns status=pending).

    Returns:
        ReportCache document with file_path populated.
    """
    rt = _validate_report_type(report_type)
    rf = _validate_report_format(report_format)

    # Check for a cached (still valid) report
    existing = await _find_cached_report(rt, rf, params)
    if existing:
        logger.info("report_cache_hit", report_type=report_type, report_id=str(existing.id))
        return existing

    institution_id = params.get("institution_id", "")
    department_id = params.get("department_id")
    program_id = params.get("program_id")
    campaign_id = params.get("campaign_id")
    academic_year = params.get("academic_year")

    if use_async:
        # Create a placeholder record and enqueue Celery task
        placeholder = ReportCache(
            institution_id=institution_id,
            department_id=department_id,
            program_id=program_id,
            campaign_id=campaign_id,
            report_type=rt,
            report_format=rf,
            academic_year=academic_year,
            parameters=params,
            file_path="",
            file_size_bytes=0,
            generated_by=generated_by,
            is_valid=False,
        )
        await placeholder.insert()

        from app.workers.report_tasks import generate_campaign_report_async

        generate_campaign_report_async.delay(
            campaign_id or "",
            report_format,
            generated_by,
        )

        logger.info("report_queued_async", report_type=report_type, task_id=str(placeholder.id))
        return placeholder

    # Synchronous generation
    institution_config = await _get_institution_config(institution_id)
    file_path = await _dispatch_generation(rt, rf, params, institution_config)

    file_size = file_path.stat().st_size if file_path.exists() else 0
    expires_at = datetime.utcnow() + timedelta(days=7)

    record = ReportCache(
        institution_id=institution_id,
        department_id=department_id,
        program_id=program_id,
        campaign_id=campaign_id,
        report_type=rt,
        report_format=rf,
        academic_year=academic_year,
        parameters=params,
        file_path=str(file_path),
        file_size_bytes=file_size,
        generated_by=generated_by,
        generated_at=datetime.utcnow(),
        is_valid=True,
        expires_at=expires_at,
    )
    await record.insert()

    logger.info(
        "report_generated",
        report_type=report_type,
        format=report_format,
        path=str(file_path),
        size_bytes=file_size,
    )
    return record


# ── Get Report File ────────────────────────────────────────────────────────────

async def get_report_file(report_id: str) -> tuple[Path, ReportCache]:
    """
    Return (file_path, cache_record) for a report.

    Raises:
        FileNotFoundError: If report record not found or file doesn't exist.
        ValueError:        If report is not yet generated (use_async pending).
    """
    record = await ReportCache.get(ObjectId(report_id))
    if not record:
        raise FileNotFoundError(f"Report {report_id} not found")

    if not record.is_valid or not record.file_path:
        raise ValueError(f"Report {report_id} is not yet available (generation may be pending)")

    file_path = Path(record.file_path)
    if not file_path.exists():
        raise FileNotFoundError(f"Report file not found on disk: {record.file_path}")

    return file_path, record


# ── List Reports ───────────────────────────────────────────────────────────────

async def list_reports(
    institution_id: str,
    page: int = 1,
    per_page: int = 20,
    report_type: Optional[str] = None,
    report_format: Optional[str] = None,
) -> tuple[list[ReportCache], int]:
    """
    Return a paginated list of ReportCache records for an institution.

    Returns:
        (items, total_count)
    """
    query: dict[str, Any] = {
        "institution_id": institution_id,
        "is_valid": True,
    }
    if report_type:
        query["report_type"] = report_type
    if report_format:
        query["report_format"] = report_format

    skip = (page - 1) * per_page
    total = await ReportCache.find(query).count()
    items = (
        await ReportCache.find(query)
        .sort([("generated_at", -1)])
        .skip(skip)
        .limit(per_page)
        .to_list()
    )
    return items, total


# ── Delete Report ──────────────────────────────────────────────────────────────

async def delete_report(report_id: str) -> bool:
    """
    Delete a report record and its file from disk.

    Returns True if deleted, False if not found.
    """
    record = await ReportCache.get(ObjectId(report_id))
    if not record:
        return False

    if record.file_path:
        try:
            Path(record.file_path).unlink(missing_ok=True)
        except Exception as exc:
            logger.warning("report_file_delete_error", path=record.file_path, error=str(exc))

    await record.delete()
    logger.info("report_deleted", report_id=report_id)
    return True


# ── Campaign Report Shortcut ───────────────────────────────────────────────────

async def get_or_generate_campaign_report(
    campaign_id: str,
    report_format: str,
    generated_by: str,
    institution_config: Optional[dict] = None,
) -> ReportCache:
    """
    High-level helper: generate or return cached campaign report.
    """
    from app.models.feedback_campaign import FeedbackCampaign

    campaign = await FeedbackCampaign.get(ObjectId(campaign_id))
    if not campaign:
        raise ValueError(f"Campaign {campaign_id} not found")

    return await generate_report(
        report_type=ReportType.CAMPAIGN_SUMMARY,
        params={
            "campaign_id": campaign_id,
            "institution_id": campaign.institution_id,
            "department_id": campaign.department_id,
            "academic_year": campaign.academic_year,
        },
        generated_by=generated_by,
        report_format=report_format,
    )


# ── Private Helpers ────────────────────────────────────────────────────────────

def _validate_report_type(report_type: str) -> ReportType:
    try:
        return ReportType(report_type)
    except ValueError:
        raise ValueError(
            f"Invalid report_type '{report_type}'. "
            f"Valid types: {[rt.value for rt in ReportType]}"
        )


def _validate_report_format(report_format: str) -> ReportFormat:
    try:
        return ReportFormat(report_format)
    except ValueError:
        raise ValueError(
            f"Invalid report_format '{report_format}'. Valid: pdf, excel"
        )


async def _find_cached_report(
    report_type: ReportType,
    report_format: ReportFormat,
    params: dict[str, Any],
) -> Optional[ReportCache]:
    """Find a valid cached report matching type, format, and key params."""
    query: dict[str, Any] = {
        "report_type": report_type,
        "report_format": report_format,
        "is_valid": True,
    }

    for key in ("campaign_id", "program_id", "institution_id", "academic_year"):
        val = params.get(key)
        if val:
            query[key] = val

    record = await ReportCache.find_one(query)
    if not record:
        return None

    # Check expiry
    if record.expires_at and record.expires_at < datetime.utcnow():
        record.is_valid = False
        await record.save()
        return None

    # Check file still exists
    if record.file_path and not Path(record.file_path).exists():
        record.is_valid = False
        await record.save()
        return None

    return record


async def _get_institution_config(institution_id: str) -> dict[str, Any]:
    """Fetch or build institution config for report headers."""
    try:
        from app.models.system_config import SystemConfig  # type: ignore

        config = await SystemConfig.find_one({"institution_id": institution_id})
        if config:
            return {
                "name": getattr(config, "institution_name", "Institution"),
                "address": getattr(config, "address", ""),
                "logo_url": getattr(config, "logo_url", ""),
                "accreditation": getattr(config, "accreditation_info", {}),
            }
    except Exception as exc:
        logger.warning("institution_config_error", error=str(exc))

    return {"name": "Institution", "address": "", "logo_url": "", "accreditation": {}}


async def _dispatch_generation(
    report_type: ReportType,
    report_format: ReportFormat,
    params: dict[str, Any],
    institution_config: dict[str, Any],
) -> Path:
    """
    Dispatch to the appropriate generator based on report_type and format.
    Returns the generated file path.
    """
    campaign_id = params.get("campaign_id")
    program_id = params.get("program_id")
    subject_id = params.get("subject_id")
    academic_year = params.get("academic_year", "")
    institution_id = params.get("institution_id", "")

    if report_format == ReportFormat.PDF:
        from app.reports.pdf_generator import (
            generate_campaign_pdf,
            generate_co_attainment_pdf,
            generate_po_attainment_pdf,
        )

        if report_type == ReportType.CAMPAIGN_SUMMARY and campaign_id:
            return await generate_campaign_pdf(campaign_id, institution_config)

        elif report_type == ReportType.CO_ATTAINMENT and subject_id:
            return await generate_co_attainment_pdf(subject_id, academic_year, institution_config)

        elif report_type == ReportType.PO_ATTAINMENT and program_id:
            return await generate_po_attainment_pdf(program_id, academic_year, institution_config)

        elif report_type in (ReportType.NBA_SAR, ReportType.NAAC_SSR):
            # For NBA/NAAC, generate PO Attainment PDF as the primary deliverable
            if program_id:
                return await generate_po_attainment_pdf(program_id, academic_year, institution_config)
            raise ValueError("program_id required for NBA/NAAC PDF report")

        else:
            raise ValueError(f"PDF generation not supported for report_type={report_type}")

    elif report_format == ReportFormat.EXCEL:
        from app.reports.excel_generator import (
            generate_campaign_excel,
            generate_po_attainment_excel,
        )

        if report_type == ReportType.CAMPAIGN_SUMMARY and campaign_id:
            return await generate_campaign_excel(campaign_id)

        elif report_type in (ReportType.PO_ATTAINMENT, ReportType.NBA_SAR) and program_id:
            return await generate_po_attainment_excel(program_id, academic_year)

        else:
            raise ValueError(f"Excel generation not supported for report_type={report_type}")

    else:
        raise ValueError(f"Unsupported report_format: {report_format}")
