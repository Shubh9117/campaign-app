"""
NBA Report Builder — NBA SAR-ready report data for AccrediFlow.

Builds Criterion 2 & 3 data, CO/PO attainment tables, and
compliance status for Self-Assessment Report (SAR) submission.
"""
from datetime import datetime
from typing import Any, Optional

import structlog
from bson import ObjectId

from app.core.config import settings

logger = structlog.get_logger()


# ── NBA CO Attainment Table ────────────────────────────────────────────────────

async def build_nba_co_attainment_table(
    subject_id: str,
    academic_year: str,
) -> dict[str, Any]:
    """
    Build NBA Criterion 3 CO Attainment table for a subject.

    Returns a structured dict with:
    - subject metadata
    - CO attainment rows in NBA format
    - summary statistics
    - NBA criterion mapping
    """
    from app.models.attainment_record import AttainmentRecord, AttainmentType
    from app.models.course_outcome import CourseOutcome
    from app.models.subject import Subject

    subject = await Subject.get(ObjectId(subject_id))
    if not subject:
        raise ValueError(f"Subject {subject_id} not found")

    cos = await CourseOutcome.find(
        {"subject_id": subject_id, "is_deleted": False, "is_active": True}
    ).sort([("co_number", 1)]).to_list()

    att_record = await AttainmentRecord.find_one(
        {
            "subject_id": subject_id,
            "academic_year": academic_year,
            "attainment_type": AttainmentType.CO,
        }
    )

    co_rows = []
    for co in cos:
        co_id = str(co.id)
        att_entry = {}
        if att_record:
            att_entry = next(
                (a for a in att_record.co_attainments if a.get("co_id") == co_id),
                {},
            )

        att_pct = att_entry.get("attainment_percentage", 0.0)
        target_pct = att_entry.get("target_percentage", settings.DEFAULT_TARGET_PERCENTAGE)
        avg_score = att_entry.get("avg_score", 0.0)
        response_count = att_entry.get("response_count", 0)

        # NBA 3-level attainment scale
        attainment_level = _nba_attainment_level(att_pct, target_pct)

        co_rows.append({
            "co_code": co.co_code,
            "co_number": co.co_number,
            "description": co.description,
            "bloom_level": co.bloom_level or "—",
            "po_mapping": [m.get("po_code", "") for m in co.po_mapping],
            "avg_score": round(avg_score, 2),
            "attainment_percentage": round(att_pct, 2),
            "target_percentage": round(target_pct, 2),
            "gap": round(target_pct - att_pct, 2),
            "attainment_level": attainment_level,
            "response_count": response_count,
            "status": "attained" if att_pct >= target_pct else "not_attained",
            # NBA 3-column format
            "direct_attainment": round(att_pct * settings.DIRECT_ATTAINMENT_WEIGHT, 2),
            "indirect_attainment": round(att_pct * settings.INDIRECT_ATTAINMENT_WEIGHT, 2),
        })

    total_cos = len(co_rows)
    attained_cos = sum(1 for r in co_rows if r["status"] == "attained")
    avg_attainment = (
        round(sum(r["attainment_percentage"] for r in co_rows) / total_cos, 2)
        if total_cos > 0
        else 0.0
    )

    compliance = "compliant" if avg_attainment >= settings.DEFAULT_TARGET_PERCENTAGE else "non_compliant"

    logger.info(
        "nba_co_table_built",
        subject_id=subject_id,
        academic_year=academic_year,
        total_cos=total_cos,
    )

    return {
        "nba_criterion": "Criterion 3 — Course Outcomes and Program Outcomes",
        "nba_sub_criterion": "3.1 — Course Outcome Attainment",
        "subject": {
            "id": subject_id,
            "code": subject.subject_code,
            "name": subject.name,
            "semester": subject.semester,
            "credits": subject.credits,
            "academic_year": academic_year,
        },
        "co_table": co_rows,
        "summary": {
            "total_cos": total_cos,
            "attained_cos": attained_cos,
            "not_attained_cos": total_cos - attained_cos,
            "avg_attainment": avg_attainment,
            "target": settings.DEFAULT_TARGET_PERCENTAGE,
            "compliance_status": compliance,
        },
        "nba_format": {
            "method": "Direct Feedback-Based Assessment",
            "scale": "1–5 Rating Scale",
            "attainment_levels": {
                "Level 3": f"≥ {settings.DEFAULT_TARGET_PERCENTAGE * 1.2:.0f}% (Fully Attained)",
                "Level 2": f"≥ {settings.DEFAULT_TARGET_PERCENTAGE:.0f}% (Attained)",
                "Level 1": f"< {settings.DEFAULT_TARGET_PERCENTAGE:.0f}% (Not Attained)",
            },
            "direct_weight": settings.DIRECT_ATTAINMENT_WEIGHT,
            "indirect_weight": settings.INDIRECT_ATTAINMENT_WEIGHT,
        },
        "generated_at": datetime.utcnow().isoformat(),
    }


# ── NBA PO Attainment Table ────────────────────────────────────────────────────

async def build_nba_po_attainment_table(
    program_id: str,
    academic_year: str,
) -> dict[str, Any]:
    """
    Build NBA Criterion 3 PO Attainment table for a program.

    Returns structured data with NBA SAR Criterion 3 format:
    - PO code, title, direct attainment, indirect attainment, final attainment,
      target, compliance level.
    """
    from app.models.attainment_record import AttainmentRecord, AttainmentType
    from app.models.program import Program
    from app.models.program_outcome import ProgramOutcome

    program = await Program.get(ObjectId(program_id))
    if not program:
        raise ValueError(f"Program {program_id} not found")

    pos = await ProgramOutcome.find(
        {"program_id": program_id, "is_deleted": False, "is_active": True}
    ).sort([("po_number", 1)]).to_list()

    att_record = await AttainmentRecord.find_one(
        {
            "program_id": program_id,
            "academic_year": academic_year,
            "attainment_type": AttainmentType.PO,
        }
    )

    po_map = {str(po.id): po for po in pos}

    po_rows = []
    for po in pos:
        po_id = str(po.id)
        att_entry = {}
        if att_record:
            att_entry = next(
                (a for a in att_record.po_attainments if a.get("po_id") == po_id),
                {},
            )

        direct = att_entry.get("direct_attainment", 0.0)
        indirect = att_entry.get("indirect_attainment", 0.0)
        final = att_entry.get("attainment_percentage") or (
            direct * settings.DIRECT_ATTAINMENT_WEIGHT
            + indirect * settings.INDIRECT_ATTAINMENT_WEIGHT
        )
        target = att_entry.get("target_percentage") or po.target_attainment

        attainment_level = _nba_attainment_level(final, target)

        po_rows.append({
            "po_code": po.po_code,
            "po_number": po.po_number,
            "title": po.title,
            "description": po.description,
            "is_nba_standard": po.is_nba_standard,
            "direct_attainment": round(direct, 2),
            "indirect_attainment": round(indirect, 2),
            "final_attainment": round(final, 2),
            "target_percentage": round(target, 2),
            "gap": round(max(0, target - final), 2),
            "attainment_level": attainment_level,
            "status": "attained" if final >= target else "not_attained",
            # NBA 3-column contribution breakdown
            "co_contribution": round(direct, 2),
            "survey_contribution": round(indirect, 2),
        })

    total_pos = len(po_rows)
    attained_pos = sum(1 for r in po_rows if r["status"] == "attained")
    avg_final = (
        round(sum(r["final_attainment"] for r in po_rows) / total_pos, 2)
        if total_pos > 0
        else 0.0
    )

    # NBA-specific: standard POs (PO1–PO12)
    nba_standard_pos = [r for r in po_rows if r["is_nba_standard"]]
    nba_attained = sum(1 for r in nba_standard_pos if r["status"] == "attained")

    logger.info(
        "nba_po_table_built",
        program_id=program_id,
        academic_year=academic_year,
        total_pos=total_pos,
    )

    return {
        "nba_criterion": "Criterion 3 — Program Outcomes",
        "nba_sub_criterion": "3.2 — Program Outcome Attainment",
        "program": {
            "id": program_id,
            "name": program.name,
            "code": program.code,
            "level": program.level,
            "short_name": program.short_name,
            "academic_year": academic_year,
        },
        "po_table": po_rows,
        "summary": {
            "total_pos": total_pos,
            "nba_standard_pos": len(nba_standard_pos),
            "attained_pos": attained_pos,
            "not_attained_pos": total_pos - attained_pos,
            "nba_attained_pos": nba_attained,
            "avg_final_attainment": avg_final,
            "target": settings.DEFAULT_TARGET_PERCENTAGE,
            "compliance_status": "compliant" if avg_final >= settings.DEFAULT_TARGET_PERCENTAGE else "non_compliant",
        },
        "nba_format": {
            "po_weightage_direct": f"{settings.DIRECT_ATTAINMENT_WEIGHT * 100:.0f}%",
            "po_weightage_indirect": f"{settings.INDIRECT_ATTAINMENT_WEIGHT * 100:.0f}%",
            "assessment_year": academic_year,
            "reference": "NBA Accreditation Manual (Tier-I/II) — Criterion 3",
        },
        "generated_at": datetime.utcnow().isoformat(),
    }


# ── NBA SAR Data (Criteria 2 & 3) ─────────────────────────────────────────────

async def build_nba_sar_data(
    program_id: str,
    academic_year: str,
) -> dict[str, Any]:
    """
    Build complete NBA SAR Criterion 2 & 3 data for a program.

    Returns a structured dict suitable for generating SAR documentation
    covering Program Educational Objectives (PEOs), Program Outcomes (POs),
    and Course Outcomes (COs).
    """
    from app.models.program import Program
    from app.models.program_outcome import ProgramOutcome
    from app.models.program_specific_outcome import ProgramSpecificOutcome  # type: ignore
    from app.models.subject import Subject

    program = await Program.get(ObjectId(program_id))
    if not program:
        raise ValueError(f"Program {program_id} not found")

    # PO attainment table
    po_table = await build_nba_po_attainment_table(program_id, academic_year)

    # Subjects for this program/year
    subjects = await Subject.find(
        {
            "program_id": program_id,
            "academic_year": academic_year,
            "is_deleted": False,
        }
    ).sort([("semester", 1)]).to_list()

    # CO tables per subject
    co_tables = []
    for subject in subjects[:20]:  # Limit to 20 subjects for performance
        try:
            co_table = await build_nba_co_attainment_table(str(subject.id), academic_year)
            co_tables.append(co_table)
        except Exception as exc:
            logger.warning("nba_co_table_error", subject_id=str(subject.id), error=str(exc))

    # PSO attainment
    try:
        pso_data = await _build_pso_data(program_id, academic_year)
    except Exception as exc:
        logger.warning("nba_pso_data_error", error=str(exc))
        pso_data = {}

    # Program info
    pos = await ProgramOutcome.find(
        {"program_id": program_id, "is_active": True, "is_deleted": False}
    ).sort([("po_number", 1)]).to_list()

    # Compute overall compliance
    compliance = await get_nba_compliance_status(program_id, academic_year)

    criterion_2 = {
        "criterion": "Criterion 2 — Program Educational Objectives",
        "peos": program.program_mission or [],
        "vision": program.program_vision or "",
        "po_count": len(pos),
        "academic_year": academic_year,
        "program_level": program.level,
        "duration_years": program.duration_years,
    }

    criterion_3 = {
        "criterion": "Criterion 3 — Program Outcomes and Course Outcomes",
        "po_attainment": po_table,
        "co_attainment_by_subject": co_tables,
        "pso_attainment": pso_data,
        "total_subjects": len(subjects),
        "subjects_assessed": len(co_tables),
    }

    logger.info(
        "nba_sar_data_built",
        program_id=program_id,
        academic_year=academic_year,
    )

    return {
        "program": {
            "id": program_id,
            "name": program.name,
            "code": program.code,
            "short_name": program.short_name,
            "level": program.level,
            "duration_years": program.duration_years,
            "nba_category": program.nba_category,
            "accreditation_year": program.accreditation_year,
        },
        "academic_year": academic_year,
        "criterion_2": criterion_2,
        "criterion_3": criterion_3,
        "compliance_summary": compliance,
        "generated_at": datetime.utcnow().isoformat(),
        "nba_reference": "NBA Accreditation Manual (Tier-I/Tier-II) 2024–25",
    }


# ── NBA Compliance Status ──────────────────────────────────────────────────────

async def get_nba_compliance_status(
    program_id: str,
    academic_year: str,
) -> dict[str, Any]:
    """
    Evaluate NBA compliance status per criterion for a program/year.

    Returns pass/fail per criterion with gap percentage and action required.
    """
    from app.models.attainment_record import AttainmentRecord, AttainmentType
    from app.models.program import Program
    from app.models.program_outcome import ProgramOutcome
    from app.models.subject import Subject

    program = await Program.get(ObjectId(program_id))
    if not program:
        raise ValueError(f"Program {program_id} not found")

    pos = await ProgramOutcome.find(
        {"program_id": program_id, "is_active": True, "is_deleted": False}
    ).to_list()

    criteria_results = []

    # Criterion 1: Minimum POs Defined (NBA requires ≥ 12 standard POs for UG)
    nba_min_pos = 12 if program.level == "UG" else 8
    po_count = len(pos)
    criteria_results.append({
        "criterion": "Criterion 3.1",
        "description": f"Program Outcomes Defined (minimum {nba_min_pos} required)",
        "actual_value": po_count,
        "required_value": nba_min_pos,
        "status": "pass" if po_count >= nba_min_pos else "fail",
        "gap": max(0, nba_min_pos - po_count),
        "action_required": (
            f"Define {nba_min_pos - po_count} additional POs to meet NBA requirement."
            if po_count < nba_min_pos
            else "No action required."
        ),
    })

    # Criterion 2: PO Attainment ≥ 60%
    po_att_record = await AttainmentRecord.find_one(
        {
            "program_id": program_id,
            "academic_year": academic_year,
            "attainment_type": AttainmentType.PO,
        }
    )
    if po_att_record and po_att_record.po_attainments:
        attainments = [a.get("attainment_percentage", 0.0) for a in po_att_record.po_attainments]
        avg_po = round(sum(attainments) / len(attainments), 2)
        attained_pos = sum(1 for a in attainments if a >= settings.DEFAULT_TARGET_PERCENTAGE)
        po_compliance_rate = round(attained_pos / len(attainments) * 100, 2)
    else:
        avg_po = 0.0
        po_compliance_rate = 0.0
        attained_pos = 0

    criteria_results.append({
        "criterion": "Criterion 3.2",
        "description": "Average PO Attainment (minimum 60% required)",
        "actual_value": avg_po,
        "required_value": settings.DEFAULT_TARGET_PERCENTAGE,
        "status": "pass" if avg_po >= settings.DEFAULT_TARGET_PERCENTAGE else "fail",
        "gap": round(max(0, settings.DEFAULT_TARGET_PERCENTAGE - avg_po), 2),
        "action_required": (
            f"Improve average PO attainment by {settings.DEFAULT_TARGET_PERCENTAGE - avg_po:.1f}% "
            "through targeted curriculum and pedagogical interventions."
            if avg_po < settings.DEFAULT_TARGET_PERCENTAGE
            else "No action required."
        ),
    })

    # Criterion 3: PO Compliance Rate ≥ 60% (≥ 60% of POs should be attained)
    criteria_results.append({
        "criterion": "Criterion 3.3",
        "description": "PO Compliance Rate — ≥ 60% of POs must meet target",
        "actual_value": f"{po_compliance_rate:.2f}%",
        "required_value": "60%",
        "status": "pass" if po_compliance_rate >= 60 else "fail",
        "gap": round(max(0, 60 - po_compliance_rate), 2),
        "action_required": (
            f"Increase number of POs meeting target. Currently {attained_pos} of {len(pos)} POs attained."
            if po_compliance_rate < 60
            else "No action required."
        ),
    })

    # Criterion 4: CO Attainment for Subjects
    subjects = await Subject.find(
        {
            "program_id": program_id,
            "academic_year": academic_year,
            "is_deleted": False,
        }
    ).to_list()

    total_subjects = len(subjects)
    assessed_subjects = await AttainmentRecord.find(
        {
            "program_id": program_id,
            "academic_year": academic_year,
            "attainment_type": AttainmentType.CO,
        }
    ).count()

    coverage_rate = round(assessed_subjects / total_subjects * 100, 2) if total_subjects > 0 else 0.0
    criteria_results.append({
        "criterion": "Criterion 3.4",
        "description": "CO Assessment Coverage — ≥ 80% of subjects must have CO attainment records",
        "actual_value": f"{coverage_rate:.2f}% ({assessed_subjects}/{total_subjects} subjects)",
        "required_value": "80%",
        "status": "pass" if coverage_rate >= 80 else ("warning" if coverage_rate >= 60 else "fail"),
        "gap": round(max(0, 80 - coverage_rate), 2),
        "action_required": (
            f"Complete CO attainment assessment for {total_subjects - assessed_subjects} remaining subjects."
            if coverage_rate < 80
            else "No action required."
        ),
    })

    # Criterion 5: Feedback Campaign Coverage
    from app.models.feedback_campaign import FeedbackCampaign, CampaignStatus

    closed_campaigns = await FeedbackCampaign.find(
        {
            "program_id": program_id,
            "academic_year": academic_year,
            "status": CampaignStatus.CLOSED,
            "is_deleted": False,
        }
    ).count()

    criteria_results.append({
        "criterion": "Criterion 3.5",
        "description": "Feedback Campaign Completion — ≥ 1 closed feedback campaign required",
        "actual_value": closed_campaigns,
        "required_value": 1,
        "status": "pass" if closed_campaigns >= 1 else "fail",
        "gap": max(0, 1 - closed_campaigns),
        "action_required": (
            "Launch and complete at least one feedback campaign for this program and academic year."
            if closed_campaigns < 1
            else "No action required."
        ),
    })

    # Overall status
    failures = [r for r in criteria_results if r["status"] == "fail"]
    warnings = [r for r in criteria_results if r["status"] == "warning"]
    overall = "compliant" if not failures else ("partially_compliant" if len(failures) <= 2 else "non_compliant")

    logger.info(
        "nba_compliance_status_evaluated",
        program_id=program_id,
        academic_year=academic_year,
        overall=overall,
        failures=len(failures),
    )

    return {
        "program_id": program_id,
        "academic_year": academic_year,
        "overall_status": overall,
        "criteria": criteria_results,
        "total_criteria": len(criteria_results),
        "passed": len([r for r in criteria_results if r["status"] == "pass"]),
        "failed": len(failures),
        "warnings": len(warnings),
        "generated_at": datetime.utcnow().isoformat(),
    }


# ── Private Helpers ────────────────────────────────────────────────────────────

def _nba_attainment_level(attainment_pct: float, target_pct: float) -> int:
    """
    Map attainment percentage to NBA 3-level scale.
    Level 3: ≥ 1.2x target (Fully Attained)
    Level 2: ≥ target (Attained)
    Level 1: < target (Not Attained)
    """
    if attainment_pct >= target_pct * 1.2:
        return 3
    elif attainment_pct >= target_pct:
        return 2
    else:
        return 1


async def _build_pso_data(program_id: str, academic_year: str) -> dict[str, Any]:
    """Build PSO attainment data for NBA SAR."""
    from app.models.attainment_record import AttainmentRecord, AttainmentType
    from app.models.program_specific_outcome import ProgramSpecificOutcome  # type: ignore

    pso_record = await AttainmentRecord.find_one(
        {
            "program_id": program_id,
            "academic_year": academic_year,
            "attainment_type": AttainmentType.PSO,
        }
    )

    psos = await ProgramSpecificOutcome.find(  # type: ignore
        {"program_id": program_id, "is_active": True, "is_deleted": False}
    ).sort([("pso_number", 1)]).to_list()

    pso_rows = []
    for pso in psos:
        pso_id = str(pso.id)
        att_entry = {}
        if pso_record:
            att_entry = next(
                (a for a in pso_record.pso_attainments if a.get("pso_id") == pso_id),
                {},
            )
        att_pct = att_entry.get("attainment_percentage", 0.0)
        target = att_entry.get("target_percentage", settings.DEFAULT_TARGET_PERCENTAGE)
        pso_rows.append({
            "pso_code": pso.pso_code if hasattr(pso, "pso_code") else f"PSO{pso.pso_number}",
            "title": pso.title if hasattr(pso, "title") else pso.description,
            "attainment_percentage": round(att_pct, 2),
            "target_percentage": round(target, 2),
            "status": "attained" if att_pct >= target else "not_attained",
            "attainment_level": _nba_attainment_level(att_pct, target),
        })

    total = len(pso_rows)
    attained = sum(1 for r in pso_rows if r["status"] == "attained")

    return {
        "pso_table": pso_rows,
        "summary": {
            "total_psos": total,
            "attained_psos": attained,
            "avg_attainment": round(
                sum(r["attainment_percentage"] for r in pso_rows) / total, 2
            ) if total > 0 else 0.0,
        },
    }
