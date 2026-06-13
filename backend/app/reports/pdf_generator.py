"""
PDF Generator — WeasyPrint-based PDF generation for AccrediFlow reports.

Renders Jinja2 HTML templates and converts to PDF via WeasyPrint.
Stores output files in uploads/reports/ and returns file paths.
"""
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

import structlog
from bson import ObjectId
from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.core.config import settings

logger = structlog.get_logger()

# Template directory relative to this file
_TEMPLATE_DIR = Path(__file__).parent / "templates"
_REPORTS_DIR = Path(settings.UPLOAD_DIR) / "reports"


def _ensure_reports_dir() -> Path:
    """Create reports output directory if it doesn't exist."""
    _REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    return _REPORTS_DIR


def _get_jinja_env() -> Environment:
    """Build a Jinja2 environment pointing at the templates directory."""
    return Environment(
        loader=FileSystemLoader(str(_TEMPLATE_DIR)),
        autoescape=select_autoescape(["html"]),
    )


def _render_template(template_name: str, context: dict[str, Any]) -> str:
    """Render a Jinja2 HTML template with the given context."""
    env = _get_jinja_env()
    template = env.get_template(template_name)
    return template.render(**context)


def _html_to_pdf(html_content: str) -> bytes:
    """Convert rendered HTML to PDF bytes using WeasyPrint."""
    try:
        from weasyprint import HTML  # type: ignore

        pdf_bytes: bytes = HTML(string=html_content, base_url=str(_TEMPLATE_DIR)).write_pdf()
        return pdf_bytes
    except ImportError as exc:
        logger.error("weasyprint_not_installed", error=str(exc))
        raise RuntimeError(
            "WeasyPrint is not installed. Install it with: pip install weasyprint"
        ) from exc


def _save_pdf(pdf_bytes: bytes, filename: str) -> Path:
    """Save PDF bytes to the reports directory and return the full path."""
    reports_dir = _ensure_reports_dir()
    file_path = reports_dir / filename
    file_path.write_bytes(pdf_bytes)
    logger.info("pdf_saved", path=str(file_path), size_bytes=len(pdf_bytes))
    return file_path


# ── Institution Config Helper ──────────────────────────────────────────────────

async def _get_institution_config(institution_id: str) -> dict[str, Any]:
    """Fetch institution configuration for report headers."""
    try:
        from app.models.system_config import SystemConfig  # type: ignore

        config = await SystemConfig.find_one({"institution_id": institution_id})
        if config:
            return {
                "name": config.institution_name or "Institution",
                "address": config.address or "",
                "logo_url": config.logo_url or "",
                "accreditation": config.accreditation_info or {},
            }
    except Exception as exc:
        logger.warning("institution_config_fetch_error", error=str(exc))

    return {
        "name": "Institution",
        "address": "",
        "logo_url": "",
        "accreditation": {},
    }


# ── Campaign PDF ───────────────────────────────────────────────────────────────

async def generate_campaign_pdf(
    campaign_id: str,
    institution_config: Optional[dict[str, Any]] = None,
) -> Path:
    """
    Generate a campaign summary PDF report.

    Fetches campaign data, responses, and analytics, renders the
    campaign_summary.html template, converts to PDF, and stores it.

    Returns:
        Path to the generated PDF file.
    """
    from app.models.feedback_campaign import FeedbackCampaign
    from app.models.feedback_response import FeedbackResponse

    campaign = await FeedbackCampaign.get(ObjectId(campaign_id))
    if not campaign:
        raise ValueError(f"Campaign {campaign_id} not found")

    if institution_config is None:
        institution_config = await _get_institution_config(campaign.institution_id)

    # Fetch responses
    responses_raw = await FeedbackResponse.find(
        {"campaign_id": campaign_id}
    ).sort([("submitted_at", -1)]).limit(200).to_list()

    # Build per-question analytics
    question_analytics = _compute_question_analytics(campaign.resolved_sections, responses_raw)

    # Collect text response samples (max 5 per text question)
    text_samples = _collect_text_samples(campaign.resolved_sections, responses_raw)

    context = {
        "institution": institution_config,
        "campaign": {
            "id": campaign_id,
            "title": campaign.title,
            "description": campaign.description or "",
            "feedback_type": campaign.feedback_type.replace("_", " ").title(),
            "academic_year": campaign.academic_year,
            "semester": campaign.semester,
            "status": campaign.status,
            "created_at": campaign.created_at.strftime("%d %B %Y"),
            "actual_start": campaign.actual_start.strftime("%d %B %Y") if campaign.actual_start else "—",
            "actual_close": campaign.actual_close.strftime("%d %B %Y") if campaign.actual_close else "—",
        },
        "stats": campaign.stats,
        "response_rate": campaign.stats.get("response_rate", 0.0),
        "total_responses": len(responses_raw),
        "question_analytics": question_analytics,
        "text_samples": text_samples,
        "generated_at": datetime.utcnow().strftime("%d %B %Y, %H:%M UTC"),
        "report_type": "Campaign Summary Report",
    }

    html = _render_template("campaign_summary.html", context)
    pdf_bytes = _html_to_pdf(html)

    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"campaign_{campaign_id}_{timestamp}.pdf"
    file_path = _save_pdf(pdf_bytes, filename)

    logger.info(
        "campaign_pdf_generated",
        campaign_id=campaign_id,
        path=str(file_path),
    )
    return file_path


# ── CO Attainment PDF ──────────────────────────────────────────────────────────

async def generate_co_attainment_pdf(
    subject_id: str,
    academic_year: str,
    institution_config: Optional[dict[str, Any]] = None,
) -> Path:
    """
    Generate a CO Attainment PDF report for a subject.

    Returns:
        Path to the generated PDF file.
    """
    from app.models.attainment_record import AttainmentRecord, AttainmentType
    from app.models.course_outcome import CourseOutcome
    from app.models.subject import Subject

    subject = await Subject.get(ObjectId(subject_id))
    if not subject:
        raise ValueError(f"Subject {subject_id} not found")

    if institution_config is None:
        institution_config = await _get_institution_config(subject.institution_id)

    # Fetch CO attainment record
    att_record = await AttainmentRecord.find_one(
        {
            "subject_id": subject_id,
            "academic_year": academic_year,
            "attainment_type": AttainmentType.CO,
        }
    )

    cos = await CourseOutcome.find(
        {"subject_id": subject_id, "is_deleted": False, "is_active": True}
    ).sort([("co_number", 1)]).to_list()

    co_table_rows = []
    for co in cos:
        co_id = str(co.id)
        att_entry = {}
        if att_record:
            att_entry = next(
                (a for a in att_record.co_attainments if a.get("co_id") == co_id),
                {},
            )

        attainment_pct = att_entry.get("attainment_percentage", 0.0)
        target_pct = att_entry.get("target_percentage", settings.DEFAULT_TARGET_PERCENTAGE)
        avg_score = att_entry.get("avg_score", 0.0)
        response_count = att_entry.get("response_count", 0)

        co_table_rows.append({
            "co_code": co.co_code,
            "description": co.description,
            "bloom_level": co.bloom_level or "—",
            "avg_score": round(avg_score, 2),
            "attainment_percentage": round(attainment_pct, 2),
            "target_percentage": round(target_pct, 2),
            "gap": round(target_pct - attainment_pct, 2),
            "response_count": response_count,
            "status": "attained" if attainment_pct >= target_pct else "not_attained",
            "status_label": "Attained" if attainment_pct >= target_pct else "Not Attained",
        })

    attained = sum(1 for row in co_table_rows if row["status"] == "attained")
    avg_attainment = (
        round(sum(r["attainment_percentage"] for r in co_table_rows) / len(co_table_rows), 2)
        if co_table_rows
        else 0.0
    )

    context = {
        "institution": institution_config,
        "subject": {
            "id": subject_id,
            "code": subject.subject_code,
            "name": subject.name,
            "semester": subject.semester,
            "credits": subject.credits,
            "subject_type": subject.subject_type,
        },
        "academic_year": academic_year,
        "co_table": co_table_rows,
        "summary": {
            "total_cos": len(co_table_rows),
            "attained_cos": attained,
            "not_attained_cos": len(co_table_rows) - attained,
            "avg_attainment": avg_attainment,
            "target": settings.DEFAULT_TARGET_PERCENTAGE,
        },
        "calculated_at": att_record.calculated_at.strftime("%d %B %Y") if att_record else "—",
        "generated_at": datetime.utcnow().strftime("%d %B %Y, %H:%M UTC"),
        "report_type": "CO Attainment Report",
    }

    html = _render_template("co_attainment_report.html", context)
    pdf_bytes = _html_to_pdf(html)

    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"co_attainment_{subject_id}_{academic_year}_{timestamp}.pdf"
    file_path = _save_pdf(pdf_bytes, filename)

    logger.info(
        "co_attainment_pdf_generated",
        subject_id=subject_id,
        academic_year=academic_year,
        path=str(file_path),
    )
    return file_path


# ── PO Attainment PDF ──────────────────────────────────────────────────────────

async def generate_po_attainment_pdf(
    program_id: str,
    academic_year: str,
    institution_config: Optional[dict[str, Any]] = None,
) -> Path:
    """
    Generate a PO Attainment PDF report for a program.

    Returns:
        Path to the generated PDF file.
    """
    from app.models.program import Program
    from app.services.analytics_service import get_po_attainment_analytics

    program = await Program.get(ObjectId(program_id))
    if not program:
        raise ValueError(f"Program {program_id} not found")

    if institution_config is None:
        institution_config = await _get_institution_config(program.institution_id)

    po_analytics = await get_po_attainment_analytics(program_id, academic_year)
    po_data = po_analytics.get("po_data", [])

    attained = sum(1 for p in po_data if p["status"] == "attained")
    avg_attainment = po_analytics.get("avg_po_attainment", 0.0)

    context = {
        "institution": institution_config,
        "program": {
            "id": program_id,
            "name": program.name,
            "code": program.code,
            "level": program.level,
            "short_name": program.short_name,
        },
        "academic_year": academic_year,
        "po_data": po_data,
        "summary": {
            "total_pos": len(po_data),
            "attained_pos": attained,
            "not_attained_pos": len(po_data) - attained,
            "avg_attainment": avg_attainment,
            "direct_weight": po_analytics.get("direct_weight", 0.8),
            "indirect_weight": po_analytics.get("indirect_weight", 0.2),
        },
        "generated_at": datetime.utcnow().strftime("%d %B %Y, %H:%M UTC"),
        "report_type": "PO Attainment Report",
    }

    html = _render_template("co_attainment_report.html", context)
    pdf_bytes = _html_to_pdf(html)

    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"po_attainment_{program_id}_{academic_year}_{timestamp}.pdf"
    file_path = _save_pdf(pdf_bytes, filename)

    logger.info(
        "po_attainment_pdf_generated",
        program_id=program_id,
        academic_year=academic_year,
        path=str(file_path),
    )
    return file_path


# ── Private Helpers ────────────────────────────────────────────────────────────

def _compute_question_analytics(
    sections: list[dict],
    responses: list,
) -> list[dict[str, Any]]:
    """Compute per-question statistics from response data."""
    question_map: dict[str, dict[str, Any]] = {}

    for section in sections:
        for q in section.get("questions", []):
            qid = q.get("question_id")
            if not qid:
                continue
            question_map[qid] = {
                "question_id": qid,
                "text": q.get("text", ""),
                "type": q.get("type", "text"),
                "section_title": section.get("title", ""),
                "scores": [],
                "text_answers": [],
                "option_counts": {},
            }

    for response in responses:
        for answer in response.answers:
            qid = answer.get("question_id")
            if qid not in question_map:
                continue
            q_data = question_map[qid]
            value = answer.get("value")
            if value is None:
                continue
            if isinstance(value, (int, float)):
                q_data["scores"].append(float(value))
            elif isinstance(value, str):
                if q_data["type"] in ("text_short", "text_long"):
                    q_data["text_answers"].append(value[:500])
                else:
                    q_data["option_counts"][value] = q_data["option_counts"].get(value, 0) + 1
            elif isinstance(value, list):
                for v in value:
                    q_data["option_counts"][str(v)] = q_data["option_counts"].get(str(v), 0) + 1

    result = []
    for qid, q_data in question_map.items():
        scores = q_data["scores"]
        row: dict[str, Any] = {
            "question_id": qid,
            "text": q_data["text"],
            "type": q_data["type"],
            "section_title": q_data["section_title"],
            "response_count": len(scores) + len(q_data["text_answers"]) + sum(q_data["option_counts"].values()),
        }
        if scores:
            row["avg_score"] = round(sum(scores) / len(scores), 2)
            row["min_score"] = min(scores)
            row["max_score"] = max(scores)
        if q_data["option_counts"]:
            row["option_distribution"] = q_data["option_counts"]
        result.append(row)

    return result


def _collect_text_samples(
    sections: list[dict],
    responses: list,
    max_per_question: int = 5,
) -> dict[str, list[str]]:
    """Collect sample text answers for text-type questions."""
    text_questions: set[str] = set()
    for section in sections:
        for q in section.get("questions", []):
            if q.get("type") in ("text_short", "text_long"):
                qid = q.get("question_id")
                if qid:
                    text_questions.add(qid)

    samples: dict[str, list[str]] = {qid: [] for qid in text_questions}

    for response in responses:
        for answer in response.answers:
            qid = answer.get("question_id")
            if qid in text_questions and isinstance(answer.get("value"), str):
                if len(samples[qid]) < max_per_question:
                    val = answer["value"].strip()
                    if val:
                        samples[qid].append(val[:300])

    return {qid: texts for qid, texts in samples.items() if texts}
