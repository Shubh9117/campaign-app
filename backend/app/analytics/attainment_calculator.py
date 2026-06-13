"""
NBA/NAAC OBE Attainment Calculation Engine.

NBA Formula:
  CO Indirect Attainment  = (avg_feedback_score / max_scale) * 100
  PO Indirect Attainment  = Σ(CO_att_i × CO_PO_weight_ij) / Σ(CO_PO_weight_ij)
  PO Final Attainment     = (Direct × 0.8) + (Indirect × 0.2)   [weights configurable]
  Attainment Level        = ≥ target (default 60%) → Attained
"""
from datetime import datetime
from typing import Optional

import structlog
from bson import ObjectId

from app.core.config import settings

logger = structlog.get_logger()


async def calculate_co_attainment(
    campaign_id: str,
    subject_id: str,
    academic_year: str,
    semester: int,
    program_id: str,
    department_id: str,
    institution_id: str,
    target_pct: float = 60.0,
) -> dict:
    """
    Compute CO-level indirect attainment from a CO feedback campaign.
    Stores result in attainment_records and returns a summary.
    """
    from app.models.feedback_response import FeedbackResponse
    from app.models.course_outcome import CourseOutcome
    from app.models.attainment_record import AttainmentRecord, AttainmentType
    from app.analytics.aggregation_pipelines import co_attainment_pipeline

    pipeline = co_attainment_pipeline(campaign_id)
    results = await FeedbackResponse.aggregate(pipeline).to_list()

    if not results:
        return {"co_attainments": [], "summary": "No responses found"}

    # Fetch CO metadata for enrichment
    co_map: dict[str, dict] = {}
    for r in results:
        co_id = r.get("co_id")
        if co_id and co_id not in co_map:
            try:
                co = await CourseOutcome.get(ObjectId(co_id))
                if co:
                    co_map[co_id] = {"co_code": co.co_code, "description": co.description}
            except Exception:
                co_map[co_id] = {"co_code": co_id, "description": ""}

    co_attainments = []
    attained_count = 0
    total_count = len(results)

    for r in results:
        co_id = r.get("co_id", "")
        att_pct = r.get("attainment_pct", 0.0)
        is_attained = att_pct >= target_pct
        if is_attained:
            attained_count += 1

        meta = co_map.get(co_id, {})
        co_attainments.append({
            "co_id": co_id,
            "co_code": meta.get("co_code", ""),
            "description": meta.get("description", ""),
            "avg_score": r.get("avg_score", 0.0),
            "max_score": r.get("max_score", 5.0),
            "response_count": r.get("response_count", 0),
            "indirect_attainment": att_pct,
            "direct_attainment": None,        # Populated by academic module
            "direct_weight": settings.DIRECT_ATTAINMENT_WEIGHT,
            "indirect_weight": settings.INDIRECT_ATTAINMENT_WEIGHT,
            "final_attainment": att_pct,      # Updated when direct is available
            "target": target_pct,
            "is_attained": is_attained,
            "calculation_details": {
                "method": "indirect_feedback_only",
                "campaign_id": campaign_id,
                "calculated_at": datetime.utcnow().isoformat(),
            },
        })

    # Upsert attainment record
    existing = await AttainmentRecord.find_one(
        {
            "subject_id": subject_id,
            "academic_year": academic_year,
            "semester": semester,
            "attainment_type": AttainmentType.CO,
        }
    )

    if existing:
        existing.co_attainments = co_attainments
        existing.version += 1
        existing.calculated_at = datetime.utcnow()
        existing.calculated_by = f"campaign:{campaign_id}"
        existing.updated_at = datetime.utcnow()
        await existing.save()
        record_id = str(existing.id)
    else:
        record = AttainmentRecord(
            institution_id=institution_id,
            department_id=department_id,
            program_id=program_id,
            academic_year=academic_year,
            semester=semester,
            attainment_type=AttainmentType.CO,
            subject_id=subject_id,
            co_attainments=co_attainments,
            calculated_by=f"campaign:{campaign_id}",
        )
        await record.insert()
        record_id = str(record.id)

    logger.info(
        "co_attainment_calculated",
        campaign_id=campaign_id,
        subject_id=subject_id,
        total_cos=total_count,
        attained=attained_count,
    )

    return {
        "record_id": record_id,
        "co_attainments": co_attainments,
        "summary": {
            "total_cos": total_count,
            "attained": attained_count,
            "not_attained": total_count - attained_count,
            "attainment_rate": round((attained_count / total_count * 100), 2) if total_count else 0,
            "target_pct": target_pct,
        },
    }


async def calculate_po_indirect_attainment(
    campaign_ids: list[str],
    program_id: str,
    academic_year: str,
    department_id: str,
    institution_id: str,
    target_pct: float = 60.0,
    feedback_weights: Optional[dict[str, float]] = None,
) -> dict:
    """
    Compute indirect PO attainment by aggregating across multiple feedback campaigns.
    feedback_weights: {campaign_type: weight} e.g. {"alumni_feedback": 0.3, "exit_survey": 0.4}
    """
    from app.models.feedback_response import FeedbackResponse
    from app.models.program_outcome import ProgramOutcome
    from app.models.attainment_record import AttainmentRecord, AttainmentType
    from app.analytics.aggregation_pipelines import po_attainment_pipeline

    # Aggregate PO scores across all campaigns
    po_aggregated: dict[str, list[float]] = {}
    po_weights_map: dict[str, list[float]] = {}
    source_details = []

    for cid in campaign_ids:
        results = await FeedbackResponse.aggregate(po_attainment_pipeline(cid)).to_list()
        campaign_weight = (feedback_weights or {}).get(cid, 1.0)

        for r in results:
            po_id = r.get("po_id", "")
            att_pct = r.get("attainment_pct", 0.0)
            if po_id not in po_aggregated:
                po_aggregated[po_id] = []
                po_weights_map[po_id] = []
            po_aggregated[po_id].append(att_pct)
            po_weights_map[po_id].append(campaign_weight)

        source_details.append({
            "campaign_id": cid,
            "weight": campaign_weight,
            "po_count": len(results),
        })

    if not po_aggregated:
        return {"po_attainments": [], "summary": "No PO feedback responses found"}

    # Fetch PO metadata
    pos = await ProgramOutcome.find(
        {"program_id": program_id, "is_active": True, "is_deleted": False}
    ).sort([("po_number", 1)]).to_list()
    po_meta = {str(p.id): p for p in pos}

    po_attainments = []
    attained_count = 0

    for po_id, scores in po_aggregated.items():
        weights = po_weights_map[po_id]
        total_w = sum(weights)
        weighted_avg = sum(s * w for s, w in zip(scores, weights)) / total_w if total_w else 0.0

        po = po_meta.get(po_id)
        is_attained = weighted_avg >= target_pct
        if is_attained:
            attained_count += 1

        po_attainments.append({
            "po_id": po_id,
            "po_code": po.po_code if po else "",
            "po_title": po.title if po else "",
            "indirect_attainment": round(weighted_avg, 2),
            "direct_attainment": None,
            "final_attainment": round(weighted_avg, 2),
            "target": po.target_attainment if po else target_pct,
            "is_attained": is_attained,
            "sources": source_details,
            "calculation_details": {
                "method": "weighted_average_indirect",
                "campaign_ids": campaign_ids,
                "calculated_at": datetime.utcnow().isoformat(),
            },
        })

    # Sort by PO number
    po_attainments.sort(key=lambda x: x.get("po_code", ""))

    # Upsert
    existing = await AttainmentRecord.find_one(
        {
            "program_id": program_id,
            "academic_year": academic_year,
            "attainment_type": AttainmentType.PO,
        }
    )
    if existing:
        existing.po_attainments = po_attainments
        existing.version += 1
        existing.calculated_at = datetime.utcnow()
        existing.updated_at = datetime.utcnow()
        await existing.save()
        record_id = str(existing.id)
    else:
        record = AttainmentRecord(
            institution_id=institution_id,
            department_id=department_id,
            program_id=program_id,
            academic_year=academic_year,
            attainment_type=AttainmentType.PO,
            po_attainments=po_attainments,
            calculated_by=f"campaigns:{','.join(campaign_ids)}",
        )
        await record.insert()
        record_id = str(record.id)

    total = len(po_attainments)
    return {
        "record_id": record_id,
        "po_attainments": po_attainments,
        "summary": {
            "total_pos": total,
            "attained": attained_count,
            "not_attained": total - attained_count,
            "attainment_rate": round((attained_count / total * 100), 2) if total else 0,
            "target_pct": target_pct,
            "source_campaigns": len(campaign_ids),
        },
    }


async def calculate_pso_attainment(
    campaign_id: str,
    program_id: str,
    academic_year: str,
    department_id: str,
    institution_id: str,
    target_pct: float = 60.0,
) -> dict:
    from app.models.feedback_response import FeedbackResponse
    from app.models.program_specific_outcome import ProgramSpecificOutcome
    from app.models.attainment_record import AttainmentRecord, AttainmentType
    from app.analytics.aggregation_pipelines import pso_attainment_pipeline

    results = await FeedbackResponse.aggregate(pso_attainment_pipeline(campaign_id)).to_list()
    if not results:
        return {"pso_attainments": [], "summary": "No responses"}

    psos = await ProgramSpecificOutcome.find(
        {"program_id": program_id, "is_active": True}
    ).to_list()
    pso_meta = {str(p.id): p for p in psos}

    pso_attainments = []
    attained_count = 0

    for r in results:
        pso_id = r.get("pso_id", "")
        att_pct = r.get("attainment_pct", 0.0)
        is_attained = att_pct >= target_pct
        if is_attained:
            attained_count += 1

        pso = pso_meta.get(pso_id)
        pso_attainments.append({
            "pso_id": pso_id,
            "pso_code": pso.pso_code if pso else "",
            "pso_title": pso.title if pso else "",
            "avg_score": r.get("avg_score", 0.0),
            "attainment_pct": att_pct,
            "target": pso.target_attainment if pso else target_pct,
            "is_attained": is_attained,
            "response_count": r.get("response_count", 0),
        })

    total = len(pso_attainments)
    return {
        "pso_attainments": pso_attainments,
        "summary": {
            "total_psos": total,
            "attained": attained_count,
            "not_attained": total - attained_count,
        },
    }


async def combine_direct_indirect_po(
    program_id: str,
    academic_year: str,
    direct_attainment: dict[str, float],
    direct_weight: float = 0.8,
    indirect_weight: float = 0.2,
) -> dict:
    """
    Combine direct (marks-based) and indirect (feedback-based) PO attainment.
    direct_attainment: {po_code: percentage}
    """
    from app.models.attainment_record import AttainmentRecord, AttainmentType

    record = await AttainmentRecord.find_one(
        {
            "program_id": program_id,
            "academic_year": academic_year,
            "attainment_type": AttainmentType.PO,
        }
    )
    if not record:
        return {"error": "No indirect PO attainment record found. Run indirect calculation first."}

    for po_att in record.po_attainments:
        po_code = po_att.get("po_code", "")
        direct = direct_attainment.get(po_code)
        if direct is not None:
            indirect = po_att.get("indirect_attainment", 0.0)
            final = round((direct * direct_weight) + (indirect * indirect_weight), 2)
            po_att["direct_attainment"] = direct
            po_att["final_attainment"] = final
            po_att["is_attained"] = final >= po_att.get("target", 60.0)

    record.updated_at = datetime.utcnow()
    await record.save()
    return {"updated": len(record.po_attainments), "po_attainments": record.po_attainments}
