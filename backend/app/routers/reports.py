"""
Reports Router — FastAPI endpoints for report generation and retrieval.
Prefix: /reports
"""
from typing import Any, Optional

import structlog
from fastapi import APIRouter, HTTPException, Query, status
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.core.dependencies import CurrentUser, HODUser, IQACUser, AdminUser

logger = structlog.get_logger()

router = APIRouter(prefix="/reports", tags=["Reports"])


# ── Request Schemas ────────────────────────────────────────────────────────────

class GenerateReportRequest(BaseModel):
    report_type: str
    params: dict[str, Any] = {}
    report_format: str = "pdf"
    use_async: bool = False


# ── Generate Report ────────────────────────────────────────────────────────────

@router.post("/generate", summary="Generate a report (PDF or Excel)")
async def generate_report(
    body: GenerateReportRequest,
    current_user: IQACUser,
) -> dict[str, Any]:
    """
    Trigger report generation.

    Body:
    - report_type: campaign_summary | co_attainment | po_attainment | nba_sar | naac_ssr | department_summary
    - params: relevant IDs and filters (campaign_id, program_id, subject_id, academic_year, institution_id)
    - report_format: pdf | excel
    - use_async: set true for large reports (returns pending status)

    Returns the ReportCache record with file details.
    """
    from app.services.report_service import generate_report as svc_generate

    # Inject institution_id from current user if not in params
    params = dict(body.params)
    if "institution_id" not in params and current_user.institution_id:
        params["institution_id"] = current_user.institution_id
    if "department_id" not in params and current_user.department_id:
        params["department_id"] = current_user.department_id

    try:
        record = await svc_generate(
            report_type=body.report_type,
            params=params,
            generated_by=str(current_user.id),
            report_format=body.report_format,
            use_async=body.use_async,
        )
        return {
            "success": True,
            "data": {
                "report_id": str(record.id),
                "report_type": record.report_type,
                "report_format": record.report_format,
                "is_valid": record.is_valid,
                "file_size_bytes": record.file_size_bytes,
                "generated_at": record.generated_at.isoformat(),
                "expires_at": record.expires_at.isoformat() if record.expires_at else None,
                "message": "Report generated successfully." if record.is_valid else "Report queued for generation.",
            },
        }
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error_code": "INVALID_PARAMS", "message": str(exc)},
        )
    except Exception as exc:
        logger.error("report_generate_error", error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error_code": "REPORT_ERROR", "message": str(exc)},
        )


# ── Download Report — PDF ──────────────────────────────────────────────────────

@router.get("/{report_id}/pdf", summary="Download a generated PDF report")
async def download_pdf(
    report_id: str,
    current_user: HODUser,
) -> FileResponse:
    """
    Stream a generated PDF report as a file download.
    Returns 404 if the report does not exist or the file is missing.
    """
    from app.services.report_service import get_report_file

    try:
        file_path, record = await get_report_file(report_id)
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error_code": "REPORT_NOT_FOUND", "message": str(exc)},
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_202_ACCEPTED,
            detail={"error_code": "REPORT_PENDING", "message": str(exc)},
        )

    if record.report_format.value != "pdf":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error_code": "WRONG_FORMAT", "message": "This report is not a PDF. Use /excel endpoint."},
        )

    filename = file_path.name
    return FileResponse(
        path=str(file_path),
        media_type="application/pdf",
        filename=filename,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


# ── Download Report — Excel ────────────────────────────────────────────────────

@router.get("/{report_id}/excel", summary="Download a generated Excel report")
async def download_excel(
    report_id: str,
    current_user: HODUser,
) -> FileResponse:
    """
    Stream a generated Excel report as a file download.
    """
    from app.services.report_service import get_report_file

    try:
        file_path, record = await get_report_file(report_id)
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error_code": "REPORT_NOT_FOUND", "message": str(exc)},
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_202_ACCEPTED,
            detail={"error_code": "REPORT_PENDING", "message": str(exc)},
        )

    if record.report_format.value != "excel":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error_code": "WRONG_FORMAT", "message": "This report is not Excel. Use /pdf endpoint."},
        )

    filename = file_path.name
    return FileResponse(
        path=str(file_path),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=filename,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


# ── Campaign Report ────────────────────────────────────────────────────────────

@router.get("/campaigns/{campaign_id}", summary="Generate/retrieve campaign summary report")
async def campaign_report(
    campaign_id: str,
    current_user: HODUser,
    format: str = Query("pdf", description="Output format: pdf or excel"),
) -> dict[str, Any]:
    """
    Generate or retrieve the campaign summary report (PDF or Excel).
    Checks cache before generating.

    Returns report_id for subsequent download via /{report_id}/pdf or /{report_id}/excel.
    """
    from app.services.report_service import get_or_generate_campaign_report

    try:
        record = await get_or_generate_campaign_report(
            campaign_id=campaign_id,
            report_format=format,
            generated_by=str(current_user.id),
        )
        return {
            "success": True,
            "data": {
                "report_id": str(record.id),
                "campaign_id": campaign_id,
                "report_format": record.report_format,
                "is_valid": record.is_valid,
                "file_size_bytes": record.file_size_bytes,
                "generated_at": record.generated_at.isoformat(),
                "download_url": f"/api/v1/reports/{record.id}/{format}",
            },
        }
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error_code": "CAMPAIGN_NOT_FOUND", "message": str(exc)},
        )
    except Exception as exc:
        logger.error("campaign_report_error", campaign_id=campaign_id, error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error_code": "REPORT_ERROR", "message": str(exc)},
        )


# ── NBA Reports ────────────────────────────────────────────────────────────────

@router.get("/nba/co-attainment", summary="NBA CO Attainment table data for a subject")
async def nba_co_attainment(
    current_user: HODUser,
    subject_id: str = Query(..., description="Subject ID"),
    academic_year: str = Query(..., description="Academic year, e.g. 2024-25"),
    generate_pdf: bool = Query(False, description="Also generate PDF and return report_id"),
) -> dict[str, Any]:
    """
    Returns NBA Criterion 3 CO Attainment table data for a subject.
    Optionally generates a PDF report.
    """
    from app.reports.nba_report import build_nba_co_attainment_table

    try:
        data = await build_nba_co_attainment_table(
            subject_id=subject_id,
            academic_year=academic_year,
        )

        response: dict[str, Any] = {"success": True, "data": data}

        if generate_pdf:
            from app.services.report_service import generate_report
            from app.models.report_cache import ReportType

            record = await generate_report(
                report_type=ReportType.CO_ATTAINMENT,
                params={
                    "subject_id": subject_id,
                    "academic_year": academic_year,
                    "institution_id": current_user.institution_id or "",
                },
                generated_by=str(current_user.id),
                report_format="pdf",
            )
            response["report"] = {
                "report_id": str(record.id),
                "download_url": f"/api/v1/reports/{record.id}/pdf",
            }

        return response

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error_code": "NOT_FOUND", "message": str(exc)},
        )
    except Exception as exc:
        logger.error("nba_co_report_error", subject_id=subject_id, error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error_code": "REPORT_ERROR", "message": str(exc)},
        )


@router.get("/nba/po-attainment", summary="NBA PO Attainment table data for a program")
async def nba_po_attainment(
    current_user: HODUser,
    program_id: str = Query(..., description="Program ID"),
    academic_year: str = Query(..., description="Academic year, e.g. 2024-25"),
    generate_pdf: bool = Query(False, description="Also generate PDF"),
    generate_excel: bool = Query(False, description="Also generate Excel"),
) -> dict[str, Any]:
    """
    Returns NBA Criterion 3 PO Attainment table data for a program.
    Optionally generates PDF and/or Excel reports.
    """
    from app.reports.nba_report import build_nba_po_attainment_table

    try:
        data = await build_nba_po_attainment_table(
            program_id=program_id,
            academic_year=academic_year,
        )

        response: dict[str, Any] = {"success": True, "data": data}

        if generate_pdf:
            from app.services.report_service import generate_report
            from app.models.report_cache import ReportType

            record = await generate_report(
                report_type=ReportType.PO_ATTAINMENT,
                params={
                    "program_id": program_id,
                    "academic_year": academic_year,
                    "institution_id": current_user.institution_id or "",
                },
                generated_by=str(current_user.id),
                report_format="pdf",
            )
            response["pdf_report"] = {
                "report_id": str(record.id),
                "download_url": f"/api/v1/reports/{record.id}/pdf",
            }

        if generate_excel:
            from app.services.report_service import generate_report
            from app.models.report_cache import ReportType

            record = await generate_report(
                report_type=ReportType.PO_ATTAINMENT,
                params={
                    "program_id": program_id,
                    "academic_year": academic_year,
                    "institution_id": current_user.institution_id or "",
                },
                generated_by=str(current_user.id),
                report_format="excel",
            )
            response["excel_report"] = {
                "report_id": str(record.id),
                "download_url": f"/api/v1/reports/{record.id}/excel",
            }

        return response

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error_code": "NOT_FOUND", "message": str(exc)},
        )
    except Exception as exc:
        logger.error("nba_po_report_error", program_id=program_id, error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error_code": "REPORT_ERROR", "message": str(exc)},
        )


@router.get("/nba/sar", summary="NBA SAR Criterion 2 & 3 data for a program")
async def nba_sar(
    current_user: IQACUser,
    program_id: str = Query(..., description="Program ID"),
    academic_year: str = Query(..., description="Academic year"),
) -> dict[str, Any]:
    """
    Returns complete NBA SAR data for Criterion 2 (PEO) and Criterion 3 (PO/CO attainment).
    Includes compliance status per criterion and overall NBA compliance summary.
    """
    from app.reports.nba_report import build_nba_sar_data

    try:
        data = await build_nba_sar_data(program_id=program_id, academic_year=academic_year)
        return {"success": True, "data": data}
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error_code": "NOT_FOUND", "message": str(exc)},
        )
    except Exception as exc:
        logger.error("nba_sar_error", program_id=program_id, error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error_code": "REPORT_ERROR", "message": str(exc)},
        )


@router.get("/nba/compliance", summary="NBA compliance status per criterion")
async def nba_compliance(
    current_user: HODUser,
    program_id: str = Query(..., description="Program ID"),
    academic_year: str = Query(..., description="Academic year"),
) -> dict[str, Any]:
    """
    Returns pass/fail per NBA criterion with gap percentage and required actions.
    """
    from app.reports.nba_report import get_nba_compliance_status

    try:
        data = await get_nba_compliance_status(program_id=program_id, academic_year=academic_year)
        return {"success": True, "data": data}
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error_code": "NOT_FOUND", "message": str(exc)},
        )
    except Exception as exc:
        logger.error("nba_compliance_error", program_id=program_id, error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error_code": "REPORT_ERROR", "message": str(exc)},
        )


# ── NAAC Reports ───────────────────────────────────────────────────────────────

@router.get("/naac/criterion-1", summary="NAAC SSR Criterion 1.4 feedback analysis")
async def naac_criterion_1(
    current_user: IQACUser,
    academic_year: str = Query(..., description="Academic year"),
) -> dict[str, Any]:
    """
    Returns structured data for NAAC SSR Criterion 1.4 (Feedback System).
    Includes:
    - Stakeholder feedback summary
    - 1.4.1 compliance assessment (all 4 required stakeholder types)
    - 1.4.2 classification (A/B/C/D)
    - Action Taken Report
    - SSR narrative text
    """
    from app.reports.naac_report import build_naac_feedback_analysis

    institution_id = current_user.institution_id or ""
    try:
        data = await build_naac_feedback_analysis(
            institution_id=institution_id,
            academic_year=academic_year,
        )
        return {"success": True, "data": data}
    except Exception as exc:
        logger.error("naac_criterion1_error", error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error_code": "REPORT_ERROR", "message": str(exc)},
        )


@router.get("/naac/stakeholder-summary", summary="NAAC stakeholder feedback summary")
async def naac_stakeholder_summary(
    current_user: IQACUser,
    academic_year: str = Query(..., description="Academic year"),
) -> dict[str, Any]:
    """
    Returns per-stakeholder type feedback summary for NAAC SSR reporting.
    Groups by: students, alumni, employers, parents, faculty, industry.
    """
    from app.reports.naac_report import get_naac_stakeholder_summary

    institution_id = current_user.institution_id or ""
    try:
        data = await get_naac_stakeholder_summary(
            institution_id=institution_id,
            academic_year=academic_year,
        )
        return {"success": True, "data": data}
    except Exception as exc:
        logger.error("naac_stakeholder_error", error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error_code": "REPORT_ERROR", "message": str(exc)},
        )


@router.get("/naac/atr", summary="NAAC Action Taken Report")
async def naac_atr(
    current_user: IQACUser,
    academic_year: str = Query(..., description="Academic year"),
) -> dict[str, Any]:
    """
    Returns NAAC-formatted Action Taken Report (ATR) for closed feedback campaigns.
    Each ATR entry includes findings, actions taken, implementation status, and responsible authority.
    """
    from app.reports.naac_report import build_action_taken_report

    institution_id = current_user.institution_id or ""
    try:
        data = await build_action_taken_report(
            institution_id=institution_id,
            academic_year=academic_year,
        )
        return {"success": True, "data": data}
    except Exception as exc:
        logger.error("naac_atr_error", error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error_code": "REPORT_ERROR", "message": str(exc)},
        )


# ── Report History ─────────────────────────────────────────────────────────────

@router.get("/history", summary="List generated report history")
async def list_report_history(
    current_user: HODUser,
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(20, ge=1, le=100, description="Items per page"),
    report_type: Optional[str] = Query(None, description="Filter by report type"),
    report_format: Optional[str] = Query(None, description="Filter by format: pdf or excel"),
) -> dict[str, Any]:
    """
    Returns paginated list of previously generated reports for the institution.
    """
    from app.services.report_service import list_reports

    institution_id = current_user.institution_id or ""
    try:
        items, total = await list_reports(
            institution_id=institution_id,
            page=page,
            per_page=per_page,
            report_type=report_type,
            report_format=report_format,
        )

        return {
            "success": True,
            "data": {
                "items": [
                    {
                        "report_id": str(r.id),
                        "report_type": r.report_type,
                        "report_format": r.report_format,
                        "academic_year": r.academic_year,
                        "campaign_id": r.campaign_id,
                        "program_id": r.program_id,
                        "file_size_bytes": r.file_size_bytes,
                        "generated_by": r.generated_by,
                        "generated_at": r.generated_at.isoformat(),
                        "expires_at": r.expires_at.isoformat() if r.expires_at else None,
                        "is_valid": r.is_valid,
                    }
                    for r in items
                ],
                "total": total,
                "page": page,
                "per_page": per_page,
                "total_pages": (total + per_page - 1) // per_page,
            },
        }
    except Exception as exc:
        logger.error("report_history_error", error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error_code": "REPORT_ERROR", "message": str(exc)},
        )


@router.delete("/{report_id}", summary="Delete a report record and file")
async def delete_report(
    report_id: str,
    current_user: IQACUser,
) -> dict[str, Any]:
    """
    Delete a generated report record and its associated file from disk.
    """
    from app.services.report_service import delete_report as svc_delete

    deleted = await svc_delete(report_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error_code": "REPORT_NOT_FOUND", "message": f"Report {report_id} not found"},
        )
    return {"success": True, "data": {"report_id": report_id, "deleted": True}}
