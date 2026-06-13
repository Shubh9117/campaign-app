"""
Analytics Service — MongoDB aggregation-based analytics for AccrediFlow.

Provides dashboard stats, CO/PO attainment analytics, trend analysis,
gap analysis, response rate overviews, and department summaries.
"""
from datetime import datetime
from typing import Any, Optional

import structlog
from bson import ObjectId

from app.core.config import settings
from app.models.attainment_record import AttainmentRecord, AttainmentType
from app.models.feedback_campaign import CampaignStatus, FeedbackCampaign
from app.models.feedback_response import FeedbackResponse
from app.models.feedback_token import FeedbackToken, TokenStatus

logger = structlog.get_logger()


async def _agg(model, pipeline: list) -> list:
    """Motor-compatible aggregation: bypasses Beanie's broken await on cursor."""
    coll = model.get_pymongo_collection()
    cursor = coll.aggregate(pipeline)        # Motor returns cursor directly (no await)
    return await cursor.to_list(length=None)



# ── Dashboard Stats ────────────────────────────────────────────────────────────

async def get_dashboard_stats(
    institution_id: str,
    department_id: Optional[str] = None,
    academic_year: Optional[str] = None,
) -> dict[str, Any]:
    """
    Returns high-level dashboard statistics:
    - Total and active campaigns
    - Overall response rate
    - CO/PO attainment overview
    - Campaigns by status breakdown
    """
    match_stage: dict[str, Any] = {
        "institution_id": institution_id,
        "is_deleted": False,
    }
    if department_id:
        match_stage["department_id"] = department_id
    if academic_year:
        match_stage["academic_year"] = academic_year

    pipeline = [
        {"$match": match_stage},
        {
            "$group": {
                "_id": "$status",
                "count": {"$sum": 1},
                "total_invited": {"$sum": "$stats.total_invited"},
                "total_responses": {"$sum": "$stats.total_responses"},
            }
        },
    ]

    status_results = await _agg(FeedbackCampaign, pipeline)

    total_campaigns = 0
    active_campaigns = 0
    total_invited = 0
    total_responses = 0
    status_breakdown: dict[str, int] = {}

    for row in status_results:
        status_val = row.get("_id", "unknown")
        count = row.get("count", 0)
        status_breakdown[status_val] = count
        total_campaigns += count
        total_invited += row.get("total_invited", 0)
        total_responses += row.get("total_responses", 0)
        if status_val == CampaignStatus.ACTIVE:
            active_campaigns = count

    overall_response_rate = (
        round(total_responses / total_invited * 100, 2) if total_invited > 0 else 0.0
    )

    # CO/PO attainment overview — average across attainment records
    att_match: dict[str, Any] = {"institution_id": institution_id}
    if department_id:
        att_match["department_id"] = department_id
    if academic_year:
        att_match["academic_year"] = academic_year

    co_pipeline = [
        {"$match": {**att_match, "attainment_type": AttainmentType.CO}},
        {"$unwind": "$co_attainments"},
        {
            "$group": {
                "_id": None,
                "avg_attainment": {"$avg": "$co_attainments.attainment_percentage"},
                "count": {"$sum": 1},
            }
        },
    ]
    po_pipeline = [
        {"$match": {**att_match, "attainment_type": AttainmentType.PO}},
        {"$unwind": "$po_attainments"},
        {
            "$group": {
                "_id": None,
                "avg_attainment": {"$avg": "$po_attainments.attainment_percentage"},
                "count": {"$sum": 1},
                "avg_target": {"$avg": "$po_attainments.target_percentage"},
            }
        },
    ]

    co_result = await _agg(AttainmentRecord, co_pipeline)
    po_result = await _agg(AttainmentRecord, po_pipeline)

    co_overview = {
        "avg_attainment": round(co_result[0]["avg_attainment"], 2) if co_result else 0.0,
        "total_cos": co_result[0]["count"] if co_result else 0,
    }
    po_overview = {
        "avg_attainment": round(po_result[0]["avg_attainment"], 2) if po_result else 0.0,
        "avg_target": round(po_result[0]["avg_target"], 2) if po_result else settings.DEFAULT_TARGET_PERCENTAGE,
        "total_pos": po_result[0]["count"] if po_result else 0,
    }

    # Recent campaign activity (last 5 campaigns)
    recent_campaigns_raw = (
        await FeedbackCampaign.find(match_stage)
        .sort([("created_at", -1)])
        .limit(5)
        .to_list()
    )
    recent_campaigns = [
        {
            "id": str(c.id),
            "title": c.title,
            "feedback_type": c.feedback_type,
            "status": c.status,
            "response_rate": c.stats.get("response_rate", 0.0),
            "academic_year": c.academic_year,
            "created_at": c.created_at.isoformat(),
        }
        for c in recent_campaigns_raw
    ]

    logger.info(
        "dashboard_stats_fetched",
        institution_id=institution_id,
        total_campaigns=total_campaigns,
    )

    return {
        "stats": {
            "total_campaigns": total_campaigns,
            "active_campaigns": active_campaigns,
            "total_responses": total_responses,
            "avg_response_rate": overall_response_rate,
            "attained_pos": po_result[0].get("attained_count", 0) if po_result else 0,
            "total_pos": po_result[0]["count"] if po_result else 0,
            "avg_co_attainment": round(co_result[0]["avg_attainment"], 2) if co_result else 0.0,
        },
        "feedback_summary": [],
        "recent_po_attainment": [],
        "response_rate_by_type": [],
        "summary": {
            "total_campaigns": total_campaigns,
            "active_campaigns": active_campaigns,
            "total_invited": total_invited,
            "total_responses": total_responses,
            "overall_response_rate": overall_response_rate,
        },
        "status_breakdown": status_breakdown,
        "co_attainment_overview": co_overview,
        "po_attainment_overview": po_overview,
        "recent_campaigns": recent_campaigns,
        "academic_year": academic_year,
        "generated_at": datetime.utcnow().isoformat(),
    }


# ── CO Attainment Analytics ────────────────────────────────────────────────────

async def get_co_attainment_analytics(
    program_id: str,
    academic_year: str,
) -> dict[str, Any]:
    """
    Returns per-subject CO attainment data for a program in a given academic year.
    Groups CO attainment records by subject and computes per-CO statistics.
    """
    pipeline = [
        {
            "$match": {
                "program_id": program_id,
                "academic_year": academic_year,
                "attainment_type": AttainmentType.CO,
            }
        },
        {"$unwind": "$co_attainments"},
        {
            "$group": {
                "_id": {
                    "subject_id": "$subject_id",
                    "co_code": "$co_attainments.co_code",
                    "co_id": "$co_attainments.co_id",
                },
                "avg_attainment": {"$avg": "$co_attainments.attainment_percentage"},
                "avg_score": {"$avg": "$co_attainments.avg_score"},
                "target": {"$first": "$co_attainments.target_percentage"},
                "co_description": {"$first": "$co_attainments.description"},
                "response_count": {"$sum": "$co_attainments.response_count"},
                "semester": {"$first": "$semester"},
            }
        },
        {
            "$group": {
                "_id": "$_id.subject_id",
                "cos": {
                    "$push": {
                        "co_code": "$_id.co_code",
                        "co_id": "$_id.co_id",
                        "description": "$co_description",
                        "avg_score": {"$round": ["$avg_score", 2]},
                        "attainment_percentage": {"$round": ["$avg_attainment", 2]},
                        "target_percentage": "$target",
                        "response_count": "$response_count",
                        "status": {
                            "$cond": [
                                {"$gte": ["$avg_attainment", {"$ifNull": ["$target", settings.DEFAULT_TARGET_PERCENTAGE]}]},
                                "attained",
                                "not_attained",
                            ]
                        },
                    }
                },
                "semester": {"$first": "$semester"},
                "subject_avg": {"$avg": "$avg_attainment"},
            }
        },
        {"$sort": {"semester": 1}},
    ]

    rows = await _agg(AttainmentRecord, pipeline)

    # Fetch subject metadata
    from app.models.subject import Subject

    subjects_data = []
    for row in rows:
        subject_id = row["_id"]
        subject = None
        if subject_id:
            try:
                subject = await Subject.get(ObjectId(subject_id))
            except Exception:
                pass

        subjects_data.append({
            "subject_id": subject_id,
            "subject_code": subject.subject_code if subject else "N/A",
            "subject_name": subject.name if subject else "Unknown",
            "semester": row.get("semester") or (subject.semester if subject else None),
            "subject_avg_attainment": round(row.get("subject_avg", 0.0), 2),
            "cos": sorted(row.get("cos", []), key=lambda x: x.get("co_code", "")),
        })

    # Program-level summary
    all_co_attainments = [
        co["attainment_percentage"]
        for subj in subjects_data
        for co in subj["cos"]
    ]
    program_avg = (
        round(sum(all_co_attainments) / len(all_co_attainments), 2)
        if all_co_attainments
        else 0.0
    )
    attained_cos = sum(
        1
        for subj in subjects_data
        for co in subj["cos"]
        if co.get("status") == "attained"
    )
    total_cos = sum(len(subj["cos"]) for subj in subjects_data)

    logger.info(
        "co_attainment_analytics_fetched",
        program_id=program_id,
        academic_year=academic_year,
        total_subjects=len(subjects_data),
    )

    return {
        "program_id": program_id,
        "academic_year": academic_year,
        "program_avg_co_attainment": program_avg,
        "total_cos": total_cos,
        "attained_cos": attained_cos,
        "attainment_rate": round(attained_cos / total_cos * 100, 2) if total_cos > 0 else 0.0,
        "subjects": subjects_data,
        "generated_at": datetime.utcnow().isoformat(),
    }


# ── PO Attainment Analytics ────────────────────────────────────────────────────

async def get_po_attainment_analytics(
    program_id: str,
    academic_year: str,
) -> dict[str, Any]:
    """
    Returns PO attainment analytics with target vs actual for a program/year.
    Aggregates both direct (CO-mapped) and indirect (survey) attainments.
    """
    pipeline = [
        {
            "$match": {
                "program_id": program_id,
                "academic_year": academic_year,
                "attainment_type": AttainmentType.PO,
            }
        },
        {"$unwind": "$po_attainments"},
        {
            "$group": {
                "_id": {
                    "po_code": "$po_attainments.po_code",
                    "po_id": "$po_attainments.po_id",
                },
                "direct_attainment": {"$avg": "$po_attainments.direct_attainment"},
                "indirect_attainment": {"$avg": "$po_attainments.indirect_attainment"},
                "final_attainment": {"$avg": "$po_attainments.attainment_percentage"},
                "target": {"$first": "$po_attainments.target_percentage"},
                "po_title": {"$first": "$po_attainments.title"},
                "po_number": {"$first": "$po_attainments.po_number"},
            }
        },
        {"$sort": {"_id.po_code": 1}},
    ]

    rows = await _agg(AttainmentRecord, pipeline)

    # Fetch PO metadata
    from app.models.program_outcome import ProgramOutcome

    po_map: dict[str, ProgramOutcome] = {}
    pos_raw = await ProgramOutcome.find(
        {"program_id": program_id, "is_deleted": False, "is_active": True}
    ).to_list()
    for po in pos_raw:
        po_map[str(po.id)] = po

    po_data = []
    for row in rows:
        po_id = row["_id"].get("po_id")
        po_obj = po_map.get(po_id)

        direct = row.get("direct_attainment") or 0.0
        indirect = row.get("indirect_attainment") or 0.0
        final = row.get("final_attainment") or (
            direct * settings.DIRECT_ATTAINMENT_WEIGHT
            + indirect * settings.INDIRECT_ATTAINMENT_WEIGHT
        )
        target = row.get("target") or (
            po_obj.target_attainment if po_obj else settings.DEFAULT_TARGET_PERCENTAGE
        )

        po_data.append({
            "po_id": po_id,
            "po_code": row["_id"].get("po_code", ""),
            "po_number": row.get("po_number") or (po_obj.po_number if po_obj else 0),
            "title": row.get("po_title") or (po_obj.title if po_obj else ""),
            "direct_attainment": round(direct, 2),
            "indirect_attainment": round(indirect, 2),
            "final_attainment": round(final, 2),
            "target_percentage": round(target, 2),
            "gap": round(target - final, 2),
            "status": "attained" if final >= target else "not_attained",
            "is_nba_standard": po_obj.is_nba_standard if po_obj else True,
        })

    # Sort by PO number
    po_data.sort(key=lambda x: x.get("po_number", 0))

    attained = sum(1 for p in po_data if p["status"] == "attained")
    total = len(po_data)
    avg_attainment = (
        round(sum(p["final_attainment"] for p in po_data) / total, 2) if total > 0 else 0.0
    )

    logger.info(
        "po_attainment_analytics_fetched",
        program_id=program_id,
        academic_year=academic_year,
        total_pos=total,
    )

    return {
        "program_id": program_id,
        "academic_year": academic_year,
        "avg_po_attainment": avg_attainment,
        "total_pos": total,
        "attained_pos": attained,
        "not_attained_pos": total - attained,
        "direct_weight": settings.DIRECT_ATTAINMENT_WEIGHT,
        "indirect_weight": settings.INDIRECT_ATTAINMENT_WEIGHT,
        "po_data": po_data,
        "generated_at": datetime.utcnow().isoformat(),
    }


# ── Trend Data ─────────────────────────────────────────────────────────────────

async def get_trend_data(
    program_id: str,
    years_count: int = 3,
) -> dict[str, Any]:
    """
    Returns multi-year PO attainment trend data for a program.
    Fetches attainment records for the last N academic years.
    """
    pipeline = [
        {
            "$match": {
                "program_id": program_id,
                "attainment_type": AttainmentType.PO,
            }
        },
        {"$unwind": "$po_attainments"},
        {
            "$group": {
                "_id": {
                    "academic_year": "$academic_year",
                    "po_code": "$po_attainments.po_code",
                },
                "avg_attainment": {"$avg": "$po_attainments.attainment_percentage"},
                "target": {"$first": "$po_attainments.target_percentage"},
                "po_number": {"$first": "$po_attainments.po_number"},
            }
        },
        {"$sort": {"_id.academic_year": -1, "_id.po_code": 1}},
    ]

    rows = await _agg(AttainmentRecord, pipeline)

    # Collect distinct academic years
    all_years: list[str] = sorted(
        set(row["_id"]["academic_year"] for row in rows), reverse=True
    )
    selected_years = all_years[:years_count]

    # Build trend matrix: po_code → {year: attainment}
    trend_map: dict[str, dict[str, float]] = {}
    target_map: dict[str, float] = {}

    for row in rows:
        year = row["_id"]["academic_year"]
        po_code = row["_id"]["po_code"]
        if year not in selected_years:
            continue
        if po_code not in trend_map:
            trend_map[po_code] = {}
        trend_map[po_code][year] = round(row.get("avg_attainment", 0.0), 2)
        if po_code not in target_map and row.get("target"):
            target_map[po_code] = row["target"]

    trend_series = []
    for po_code, year_data in trend_map.items():
        yearly = [
            {"year": y, "attainment": year_data.get(y, 0.0)}
            for y in sorted(selected_years)
        ]
        trend_series.append({
            "po_code": po_code,
            "target": target_map.get(po_code, settings.DEFAULT_TARGET_PERCENTAGE),
            "trend": yearly,
            "change": (
                round(yearly[-1]["attainment"] - yearly[0]["attainment"], 2)
                if len(yearly) >= 2
                else 0.0
            ),
        })

    trend_series.sort(key=lambda x: x["po_code"])

    # Year-level summary (average across all POs per year)
    year_summary = []
    for year in sorted(selected_years):
        attainments = [
            ts["trend"][i]["attainment"]
            for ts in trend_series
            for i, y_data in enumerate(ts["trend"])
            if y_data["year"] == year
        ]
        year_summary.append({
            "year": year,
            "avg_attainment": round(sum(attainments) / len(attainments), 2) if attainments else 0.0,
        })

    logger.info(
        "trend_data_fetched",
        program_id=program_id,
        years_count=years_count,
        available_years=len(selected_years),
    )

    return {
        "program_id": program_id,
        "years_analyzed": selected_years,
        "po_trends": trend_series,
        "year_summary": year_summary,
        "generated_at": datetime.utcnow().isoformat(),
    }


# ── Gap Analysis ───────────────────────────────────────────────────────────────

async def get_gap_analysis(
    program_id: str,
    academic_year: str,
) -> dict[str, Any]:
    """
    Returns POs below target with gap percentage and recommended actions.
    """
    po_analytics = await get_po_attainment_analytics(program_id, academic_year)
    po_data = po_analytics.get("po_data", [])

    gaps = [p for p in po_data if p["status"] == "not_attained"]
    gaps.sort(key=lambda x: x["gap"], reverse=True)  # largest gap first

    gap_records = []
    for p in gaps:
        gap_pct = p["gap"]
        severity = "critical" if gap_pct > 20 else ("moderate" if gap_pct > 10 else "minor")
        gap_records.append({
            **p,
            "severity": severity,
            "recommended_actions": _get_gap_recommendations(p["po_code"], gap_pct, severity),
        })

    attained_data = [p for p in po_data if p["status"] == "attained"]

    logger.info(
        "gap_analysis_fetched",
        program_id=program_id,
        academic_year=academic_year,
        gap_count=len(gap_records),
    )

    return {
        "program_id": program_id,
        "academic_year": academic_year,
        "total_pos": len(po_data),
        "attained_pos": len(attained_data),
        "gap_pos": len(gap_records),
        "overall_compliance": round(len(attained_data) / len(po_data) * 100, 2) if po_data else 0.0,
        "gaps": gap_records,
        "attained": attained_data,
        "generated_at": datetime.utcnow().isoformat(),
    }


def _get_gap_recommendations(po_code: str, gap_pct: float, severity: str) -> list[str]:
    """Generate context-aware recommendations based on PO gap severity."""
    base = [
        f"Review indirect assessment methods for {po_code} to improve survey coverage.",
        "Increase frequency of feedback campaigns targeting this outcome.",
    ]
    if severity == "critical":
        return [
            f"Immediate curriculum review recommended for {po_code}.",
            "Engage alumni and industry experts to validate outcome relevance.",
            f"Target at least {round(gap_pct, 1)}% improvement via structured co-curricular activities.",
        ] + base
    elif severity == "moderate":
        return [
            f"Introduce supplementary learning activities mapped to {po_code}.",
            "Conduct faculty development workshops focused on this outcome.",
        ] + base
    else:
        return base


# ── Response Rate Overview ─────────────────────────────────────────────────────

async def get_response_rate_overview(
    institution_id: str,
    academic_year: Optional[str] = None,
) -> dict[str, Any]:
    """
    Returns per-campaign response rate data for an institution/year.
    """
    match_stage: dict[str, Any] = {
        "institution_id": institution_id,
        "is_deleted": False,
    }
    if academic_year:
        match_stage["academic_year"] = academic_year

    campaigns = (
        await FeedbackCampaign.find(match_stage)
        .sort([("created_at", -1)])
        .to_list()
    )

    campaign_rates = []
    for c in campaigns:
        total_invited = c.stats.get("total_invited", 0)
        total_responses = c.stats.get("total_responses", 0)
        rate = round(total_responses / total_invited * 100, 2) if total_invited > 0 else 0.0
        campaign_rates.append({
            "campaign_id": str(c.id),
            "title": c.title,
            "feedback_type": c.feedback_type,
            "status": c.status,
            "academic_year": c.academic_year,
            "total_invited": total_invited,
            "total_responses": total_responses,
            "response_rate": rate,
            "department_id": c.department_id,
            "created_at": c.created_at.isoformat(),
        })

    # Aggregate by feedback type
    type_summary: dict[str, dict] = {}
    for cr in campaign_rates:
        ft = cr["feedback_type"]
        if ft not in type_summary:
            type_summary[ft] = {"count": 0, "total_invited": 0, "total_responses": 0}
        type_summary[ft]["count"] += 1
        type_summary[ft]["total_invited"] += cr["total_invited"]
        type_summary[ft]["total_responses"] += cr["total_responses"]

    for ft, data in type_summary.items():
        data["avg_response_rate"] = (
            round(data["total_responses"] / data["total_invited"] * 100, 2)
            if data["total_invited"] > 0
            else 0.0
        )

    overall_total_invited = sum(c["total_invited"] for c in campaign_rates)
    overall_total_responses = sum(c["total_responses"] for c in campaign_rates)
    overall_rate = (
        round(overall_total_responses / overall_total_invited * 100, 2)
        if overall_total_invited > 0
        else 0.0
    )

    logger.info(
        "response_rate_overview_fetched",
        institution_id=institution_id,
        campaign_count=len(campaign_rates),
    )

    return {
        "institution_id": institution_id,
        "academic_year": academic_year,
        "overall_response_rate": overall_rate,
        "total_campaigns": len(campaign_rates),
        "total_invited": overall_total_invited,
        "total_responses": overall_total_responses,
        "campaigns": campaign_rates,
        "by_feedback_type": type_summary,
        "generated_at": datetime.utcnow().isoformat(),
    }


# ── Department Summary ─────────────────────────────────────────────────────────

async def get_department_summary(
    department_id: str,
    academic_year: Optional[str] = None,
) -> dict[str, Any]:
    """
    Returns per-feedback-type statistics for a department.
    Includes response rates, attainment averages, and campaign counts.
    """
    match_stage: dict[str, Any] = {
        "department_id": department_id,
        "is_deleted": False,
    }
    if academic_year:
        match_stage["academic_year"] = academic_year

    pipeline = [
        {"$match": match_stage},
        {
            "$group": {
                "_id": "$feedback_type",
                "total_campaigns": {"$sum": 1},
                "active_campaigns": {
                    "$sum": {"$cond": [{"$eq": ["$status", CampaignStatus.ACTIVE]}, 1, 0]}
                },
                "closed_campaigns": {
                    "$sum": {"$cond": [{"$eq": ["$status", CampaignStatus.CLOSED]}, 1, 0]}
                },
                "total_invited": {"$sum": "$stats.total_invited"},
                "total_responses": {"$sum": "$stats.total_responses"},
                "avg_response_rate": {"$avg": "$stats.response_rate"},
            }
        },
        {"$sort": {"_id": 1}},
    ]

    rows = await _agg(FeedbackCampaign, pipeline)

    feedback_type_stats = []
    for row in rows:
        total_inv = row.get("total_invited", 0)
        total_resp = row.get("total_responses", 0)
        feedback_type_stats.append({
            "feedback_type": row["_id"],
            "total_campaigns": row["total_campaigns"],
            "active_campaigns": row["active_campaigns"],
            "closed_campaigns": row["closed_campaigns"],
            "total_invited": total_inv,
            "total_responses": total_resp,
            "response_rate": round(total_resp / total_inv * 100, 2) if total_inv > 0 else 0.0,
        })

    # CO attainment summary for this department
    co_att_pipeline = [
        {"$match": {**{"department_id": department_id}, **({"academic_year": academic_year} if academic_year else {})}},
        {"$match": {"attainment_type": AttainmentType.CO}},
        {"$unwind": "$co_attainments"},
        {
            "$group": {
                "_id": None,
                "avg": {"$avg": "$co_attainments.attainment_percentage"},
                "count": {"$sum": 1},
                "attained": {
                    "$sum": {
                        "$cond": [
                            {"$gte": ["$co_attainments.attainment_percentage", settings.DEFAULT_TARGET_PERCENTAGE]},
                            1,
                            0,
                        ]
                    }
                },
            }
        },
    ]
    co_att_result = await _agg(AttainmentRecord, co_att_pipeline)
    co_summary = {
        "avg_attainment": round(co_att_result[0]["avg"], 2) if co_att_result else 0.0,
        "total_cos": co_att_result[0]["count"] if co_att_result else 0,
        "attained_cos": co_att_result[0]["attained"] if co_att_result else 0,
    }

    # Fetch department info
    from app.models.department import Department

    dept = None
    try:
        dept = await Department.get(ObjectId(department_id))
    except Exception:
        pass

    logger.info(
        "department_summary_fetched",
        department_id=department_id,
        academic_year=academic_year,
    )

    return {
        "department_id": department_id,
        "department_name": dept.name if dept else "Unknown",
        "department_code": dept.code if dept else "N/A",
        "academic_year": academic_year,
        "feedback_type_stats": feedback_type_stats,
        "co_attainment_summary": co_summary,
        "generated_at": datetime.utcnow().isoformat(),
    }


# ── Program Analytics ──────────────────────────────────────────────────────────

async def get_program_analytics(
    program_id: str,
    academic_year: Optional[str] = None,
) -> dict[str, Any]:
    """
    Returns comprehensive analytics for a specific program:
    CO attainment, PO attainment, and response rate data.
    """
    current_year = academic_year or _current_academic_year()

    co_data = await get_co_attainment_analytics(program_id, current_year)
    po_data = await get_po_attainment_analytics(program_id, current_year)
    gap_data = await get_gap_analysis(program_id, current_year)

    # Campaign stats for this program
    campaigns = await FeedbackCampaign.find(
        {"program_id": program_id, "is_deleted": False, **({"academic_year": current_year} if current_year else {})}
    ).to_list()

    total_inv = sum(c.stats.get("total_invited", 0) for c in campaigns)
    total_resp = sum(c.stats.get("total_responses", 0) for c in campaigns)

    from app.models.program import Program

    program = None
    try:
        program = await Program.get(ObjectId(program_id))
    except Exception:
        pass

    return {
        "program_id": program_id,
        "program_name": program.name if program else "Unknown",
        "program_code": program.code if program else "N/A",
        "academic_year": current_year,
        "campaign_stats": {
            "total_campaigns": len(campaigns),
            "total_invited": total_inv,
            "total_responses": total_resp,
            "response_rate": round(total_resp / total_inv * 100, 2) if total_inv > 0 else 0.0,
        },
        "co_attainment": {
            "avg": co_data["program_avg_co_attainment"],
            "total": co_data["total_cos"],
            "attained": co_data["attained_cos"],
        },
        "po_attainment": {
            "avg": po_data["avg_po_attainment"],
            "total": po_data["total_pos"],
            "attained": po_data["attained_pos"],
        },
        "gap_summary": {
            "gap_pos": gap_data["gap_pos"],
            "compliance_rate": gap_data["overall_compliance"],
        },
        "generated_at": datetime.utcnow().isoformat(),
    }


def _current_academic_year() -> str:
    """Infer current academic year from today's date."""
    now = datetime.utcnow()
    if now.month >= 6:
        return f"{now.year}-{str(now.year + 1)[-2:]}"
    return f"{now.year - 1}-{str(now.year)[-2:]}"
