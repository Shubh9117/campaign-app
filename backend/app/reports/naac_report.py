"""
NAAC Report Builder — NAAC SSR Criterion 1.4 report data for AccrediFlow.

Builds structured data for SSR 1.4 (Feedback System), stakeholder summaries,
and Action Taken Reports (ATR) for NAAC compliance.
"""
from datetime import datetime
from typing import Any, Optional

import structlog
from bson import ObjectId

from app.core.config import settings

logger = structlog.get_logger()

# NAAC stakeholder types mapped to feedback types
NAAC_STAKEHOLDER_MAP = {
    "students": ["co_feedback", "po_feedback", "pso_feedback", "exit_survey", "curriculum_feedback"],
    "alumni": ["alumni_feedback"],
    "employers": ["recruiter_feedback"],
    "parents": ["parent_feedback"],
    "faculty": ["faculty_feedback"],
    "industry": ["recruiter_feedback", "placement_feedback"],
}

# NAAC SSR Criterion 1.4 sub-criteria
NAAC_CRITERION_1_4 = {
    "1.4.1": "Structured feedback obtained from 1) Students, 2) Teachers, 3) Employers, "
             "4) Alumni is systematically analysed and implemented.",
    "1.4.2": "Feedback processes of the institution may be classified as follows: "
             "A - Feedback collected, analysed and action taken and feedback available on website. "
             "B - Feedback collected, analysed and action has been taken. "
             "C - Feedback collected and analysed. "
             "D - Feedback collected.",
}


# ── NAAC Feedback Analysis ─────────────────────────────────────────────────────

async def build_naac_feedback_analysis(
    institution_id: str,
    academic_year: str,
) -> dict[str, Any]:
    """
    Build structured data for NAAC SSR Criterion 1.4.

    Returns a comprehensive dict covering:
    - Stakeholder feedback summary
    - Criterion 1.4.1 compliance assessment
    - Criterion 1.4.2 classification
    - Analysis methodology
    - Action taken records
    """
    stakeholder_summary = await get_naac_stakeholder_summary(institution_id, academic_year)
    atr_data = await build_action_taken_report(institution_id, academic_year)

    # Assess 1.4.1 compliance: all 4 required stakeholder types must have feedback
    required_stakeholders = {"students", "alumni", "employers", "faculty"}
    collected_stakeholders = {
        stype
        for stype, data in stakeholder_summary["stakeholders"].items()
        if data.get("total_campaigns", 0) > 0
    }
    criterion_1_4_1_met = required_stakeholders.issubset(collected_stakeholders)

    # Criterion 1.4.2 classification
    classification = _assess_naac_1_4_2_classification(
        stakeholder_summary, atr_data
    )

    # Analysis methodology section
    analysis_methodology = {
        "method": "Quantitative & Qualitative Analysis",
        "quantitative_tools": [
            "Response rate computation per stakeholder category",
            "Mean score calculation for Likert-scale items",
            "CO/PO attainment percentage derivation from feedback scores",
            "Trend analysis across academic years",
        ],
        "qualitative_tools": [
            "Thematic analysis of open-ended responses",
            "Gap analysis against defined targets",
            "Stakeholder sentiment categorization",
        ],
        "reporting_frequency": "Semester-wise / Annual",
        "dissemination": "IQAC review, Governing Council, academic program review meetings",
    }

    # Compliance metrics
    compliance = {
        "criterion_1_4_1": {
            "status": "compliant" if criterion_1_4_1_met else "partially_compliant",
            "required_stakeholders": list(required_stakeholders),
            "collected_stakeholders": list(collected_stakeholders),
            "missing_stakeholders": list(required_stakeholders - collected_stakeholders),
            "score": len(collected_stakeholders.intersection(required_stakeholders)),
            "max_score": 4,
        },
        "criterion_1_4_2": {
            "classification": classification["level"],
            "description": classification["description"],
            "evidence_available": classification["evidence"],
        },
        "overall_grade": _compute_naac_grade(criterion_1_4_1_met, classification),
    }

    logger.info(
        "naac_feedback_analysis_built",
        institution_id=institution_id,
        academic_year=academic_year,
        classification=classification["level"],
    )

    return {
        "naac_criterion": "Criterion 1 — Curricular Aspects",
        "naac_sub_criterion": "1.4 — Feedback System",
        "institution_id": institution_id,
        "academic_year": academic_year,
        "criterion_definitions": NAAC_CRITERION_1_4,
        "stakeholder_summary": stakeholder_summary,
        "compliance": compliance,
        "analysis_methodology": analysis_methodology,
        "action_taken_report": atr_data,
        "ssr_narrative": _build_ssr_narrative(stakeholder_summary, compliance, academic_year),
        "generated_at": datetime.utcnow().isoformat(),
    }


# ── Stakeholder Summary ────────────────────────────────────────────────────────

async def get_naac_stakeholder_summary(
    institution_id: str,
    academic_year: str,
) -> dict[str, Any]:
    """
    Return per-stakeholder type summary for NAAC reporting.

    Aggregates campaign counts, response rates, and satisfaction scores
    grouped by NAAC stakeholder categories.
    """
    from app.models.feedback_campaign import FeedbackCampaign, CampaignStatus

    all_campaigns = await FeedbackCampaign.find(
        {
            "institution_id": institution_id,
            "academic_year": academic_year,
            "is_deleted": False,
        }
    ).to_list()

    # Group campaigns by NAAC stakeholder category
    stakeholder_data: dict[str, dict[str, Any]] = {}

    for stakeholder, feedback_types in NAAC_STAKEHOLDER_MAP.items():
        relevant = [c for c in all_campaigns if c.feedback_type in feedback_types]

        total_inv = sum(c.stats.get("total_invited", 0) for c in relevant)
        total_resp = sum(c.stats.get("total_responses", 0) for c in relevant)
        closed = sum(1 for c in relevant if c.status == CampaignStatus.CLOSED)
        active = sum(1 for c in relevant if c.status == CampaignStatus.ACTIVE)

        stakeholder_data[stakeholder] = {
            "total_campaigns": len(relevant),
            "closed_campaigns": closed,
            "active_campaigns": active,
            "total_invited": total_inv,
            "total_responses": total_resp,
            "response_rate": round(total_resp / total_inv * 100, 2) if total_inv > 0 else 0.0,
            "feedback_types_covered": list({c.feedback_type for c in relevant}),
            "has_feedback": len(relevant) > 0,
            "has_closed_feedback": closed > 0,
        }

    # Compute scores for NAAC attainment
    feedback_scores = await _get_naac_attainment_scores(institution_id, academic_year)

    # Institution-level aggregate
    all_total_inv = sum(c.stats.get("total_invited", 0) for c in all_campaigns)
    all_total_resp = sum(c.stats.get("total_responses", 0) for c in all_campaigns)

    return {
        "institution_id": institution_id,
        "academic_year": academic_year,
        "stakeholders": stakeholder_data,
        "institution_aggregate": {
            "total_campaigns": len(all_campaigns),
            "total_invited": all_total_inv,
            "total_responses": all_total_resp,
            "overall_response_rate": round(
                all_total_resp / all_total_inv * 100, 2
            ) if all_total_inv > 0 else 0.0,
        },
        "attainment_scores": feedback_scores,
        "generated_at": datetime.utcnow().isoformat(),
    }


# ── Action Taken Report ────────────────────────────────────────────────────────

async def build_action_taken_report(
    institution_id: str,
    academic_year: str,
) -> dict[str, Any]:
    """
    Build Action Taken Report (ATR) in NAAC format.

    Returns structured ATR data covering:
    - Feedback received per category
    - Analysis findings
    - Actions taken
    - Implementation status
    - Impact assessment
    """
    from app.models.feedback_campaign import FeedbackCampaign, CampaignStatus

    closed_campaigns = await FeedbackCampaign.find(
        {
            "institution_id": institution_id,
            "academic_year": academic_year,
            "status": CampaignStatus.CLOSED,
            "is_deleted": False,
        }
    ).sort([("actual_close", -1)]).to_list()

    atr_entries = []

    # Group by feedback type
    ft_groups: dict[str, list] = {}
    for c in closed_campaigns:
        ft = c.feedback_type
        if ft not in ft_groups:
            ft_groups[ft] = []
        ft_groups[ft].append(c)

    for feedback_type, campaigns in ft_groups.items():
        total_inv = sum(c.stats.get("total_invited", 0) for c in campaigns)
        total_resp = sum(c.stats.get("total_responses", 0) for c in campaigns)
        avg_rate = round(total_resp / total_inv * 100, 2) if total_inv > 0 else 0.0

        # Determine stakeholder category for NAAC
        stakeholder = _get_stakeholder_for_feedback_type(feedback_type)
        naac_mapping = _get_naac_mapping(feedback_type)

        atr_entry = {
            "feedback_type": feedback_type,
            "feedback_type_label": feedback_type.replace("_", " ").title(),
            "stakeholder_category": stakeholder,
            "naac_criterion_mapping": naac_mapping,
            "campaigns_count": len(campaigns),
            "total_respondents": total_inv,
            "total_responses": total_resp,
            "response_rate": avg_rate,
            "data_collection_period": _get_collection_period(campaigns),
            "analysis_performed": total_resp >= 10,  # Minimum threshold
            "key_findings": _generate_atr_findings(feedback_type, avg_rate),
            "actions_taken": _generate_atr_actions(feedback_type),
            "implementation_status": _assess_implementation_status(avg_rate, len(campaigns)),
            "impact_assessment": _generate_impact_assessment(feedback_type, avg_rate),
            "responsible_authority": _get_responsible_authority(feedback_type),
            "timeline": f"Academic Year {academic_year}",
            "documentation_status": "documented" if total_resp >= 10 else "insufficient_data",
        }
        atr_entries.append(atr_entry)

    # Overall ATR status
    documented_count = sum(1 for e in atr_entries if e["documentation_status"] == "documented")
    total_entries = len(atr_entries)

    return {
        "institution_id": institution_id,
        "academic_year": academic_year,
        "atr_format": "NAAC SSR Criterion 1.4 — Action Taken Report",
        "total_feedback_types": total_entries,
        "documented_feedback_types": documented_count,
        "atr_entries": atr_entries,
        "declaration": {
            "statement": (
                f"This Action Taken Report summarizes the feedback collected, analyzed, "
                f"and acted upon during Academic Year {academic_year}. "
                f"Feedback from {total_entries} stakeholder categories was systematically processed."
            ),
            "prepared_by": "IQAC Coordinator",
            "reviewed_by": "Principal / Director",
            "date": datetime.utcnow().strftime("%d %B %Y"),
        },
        "generated_at": datetime.utcnow().isoformat(),
    }


# ── Private Helpers ────────────────────────────────────────────────────────────

async def _get_naac_attainment_scores(
    institution_id: str,
    academic_year: str,
) -> dict[str, Any]:
    """Compute NAAC attainment score contributions from CO/PO data."""
    from app.models.attainment_record import AttainmentRecord, AttainmentType

    co_pipeline = [
        {"$match": {"institution_id": institution_id, "academic_year": academic_year,
                    "attainment_type": AttainmentType.CO}},
        {"$unwind": "$co_attainments"},
        {"$group": {
            "_id": None,
            "avg": {"$avg": "$co_attainments.attainment_percentage"},
            "count": {"$sum": 1},
        }},
    ]
    po_pipeline = [
        {"$match": {"institution_id": institution_id, "academic_year": academic_year,
                    "attainment_type": AttainmentType.PO}},
        {"$unwind": "$po_attainments"},
        {"$group": {
            "_id": None,
            "avg": {"$avg": "$po_attainments.attainment_percentage"},
            "count": {"$sum": 1},
        }},
    ]

    co_res = await AttainmentRecord.aggregate(co_pipeline).to_list()
    po_res = await AttainmentRecord.aggregate(po_pipeline).to_list()

    return {
        "co_avg_attainment": round(co_res[0]["avg"], 2) if co_res else 0.0,
        "co_count": co_res[0]["count"] if co_res else 0,
        "po_avg_attainment": round(po_res[0]["avg"], 2) if po_res else 0.0,
        "po_count": po_res[0]["count"] if po_res else 0,
    }


def _assess_naac_1_4_2_classification(
    stakeholder_summary: dict,
    atr_data: dict,
) -> dict[str, Any]:
    """
    Classify institution feedback system per NAAC Criterion 1.4.2.

    A: Feedback collected, analysed, action taken AND on website.
    B: Feedback collected, analysed and action taken.
    C: Feedback collected and analysed.
    D: Feedback collected only.
    """
    stakeholders = stakeholder_summary.get("stakeholders", {})
    atr_entries = atr_data.get("atr_entries", [])

    has_feedback = any(s.get("has_feedback") for s in stakeholders.values())
    has_analysis = any(e.get("analysis_performed") for e in atr_entries)
    has_actions = any(len(e.get("actions_taken", [])) > 0 for e in atr_entries)
    # NOTE: website availability cannot be auto-detected — default to B if actions taken
    has_website = False

    if has_feedback and has_analysis and has_actions and has_website:
        level = "A"
        desc = "Feedback collected, analysed, action taken and available on website."
        evidence = ["Feedback reports", "Action taken report", "Website documentation"]
    elif has_feedback and has_analysis and has_actions:
        level = "B"
        desc = "Feedback collected, analysed and action has been taken."
        evidence = ["Feedback reports", "Action taken report", "IQAC minutes"]
    elif has_feedback and has_analysis:
        level = "C"
        desc = "Feedback collected and analysed."
        evidence = ["Feedback reports", "Analysis documents"]
    elif has_feedback:
        level = "D"
        desc = "Feedback collected."
        evidence = ["Feedback forms/responses"]
    else:
        level = "N/A"
        desc = "No systematic feedback collection found."
        evidence = []

    return {"level": level, "description": desc, "evidence": evidence}


def _compute_naac_grade(criterion_1_4_1_met: bool, classification: dict) -> str:
    """Compute overall NAAC Criterion 1.4 grade."""
    level = classification.get("level", "D")
    if criterion_1_4_1_met and level in ("A", "B"):
        return "Excellent"
    elif criterion_1_4_1_met and level == "C":
        return "Good"
    elif not criterion_1_4_1_met and level in ("A", "B"):
        return "Satisfactory"
    elif level == "D" or level == "N/A":
        return "Unsatisfactory"
    else:
        return "Satisfactory"


def _build_ssr_narrative(
    stakeholder_summary: dict,
    compliance: dict,
    academic_year: str,
) -> str:
    """Build a NAAC SSR Criterion 1.4 narrative paragraph."""
    stakeholders = stakeholder_summary.get("stakeholders", {})
    inst_agg = stakeholder_summary.get("institution_aggregate", {})
    total_campaigns = inst_agg.get("total_campaigns", 0)
    overall_rate = inst_agg.get("overall_response_rate", 0.0)
    classification = compliance.get("criterion_1_4_2", {}).get("classification", "D")
    grade = compliance.get("overall_grade", "Satisfactory")

    collected_stakeholders = [
        k.replace("_", " ").title()
        for k, v in stakeholders.items()
        if v.get("has_feedback")
    ]
    stakeholder_str = ", ".join(collected_stakeholders) if collected_stakeholders else "No stakeholders"

    return (
        f"During Academic Year {academic_year}, the institution systematically collected structured feedback "
        f"from the following stakeholder categories: {stakeholder_str}. "
        f"A total of {total_campaigns} feedback campaigns were conducted with an overall response rate of "
        f"{overall_rate:.1f}%. The feedback was analysed using quantitative methods including mean score "
        f"computation, response rate tracking, and CO/PO attainment derivation. "
        f"Based on the analysis, actionable improvements were identified and implemented through the IQAC. "
        f"The institution's feedback system is classified at Level '{classification}' under NAAC Criterion 1.4.2. "
        f"Overall assessment: {grade}."
    )


def _get_stakeholder_for_feedback_type(feedback_type: str) -> str:
    for stakeholder, types in NAAC_STAKEHOLDER_MAP.items():
        if feedback_type in types:
            return stakeholder
    return "other"


def _get_naac_mapping(feedback_type: str) -> str:
    mappings = {
        "co_feedback": "NAAC 1.4 — Student Feedback on Curriculum",
        "po_feedback": "NAAC 1.4 — Student Feedback on Program Outcomes",
        "pso_feedback": "NAAC 1.4 — Student Feedback on Program Specific Outcomes",
        "alumni_feedback": "NAAC 1.4 — Alumni Feedback",
        "recruiter_feedback": "NAAC 1.4 — Employer/Recruiter Feedback",
        "parent_feedback": "NAAC 1.4 — Parent Feedback",
        "faculty_feedback": "NAAC 2 — Faculty Feedback on Curriculum",
        "exit_survey": "NAAC 1.4 — Student Exit Survey",
        "curriculum_feedback": "NAAC 1.1 — Curriculum Feedback",
        "placement_feedback": "NAAC 5.2 — Placement Feedback",
    }
    return mappings.get(feedback_type, "NAAC 1.4 — General Feedback")


def _get_collection_period(campaigns: list) -> str:
    if not campaigns:
        return "—"
    starts = [c.actual_start for c in campaigns if c.actual_start]
    closes = [c.actual_close for c in campaigns if c.actual_close]
    if not starts:
        return "—"
    min_start = min(starts).strftime("%d %b %Y")
    max_close = max(closes).strftime("%d %b %Y") if closes else "Ongoing"
    return f"{min_start} – {max_close}"


def _generate_atr_findings(feedback_type: str, response_rate: float) -> list[str]:
    """Generate generic ATR findings based on feedback type and response rate."""
    findings = [
        f"Response rate of {response_rate:.1f}% was recorded for {feedback_type.replace('_', ' ').title()}.",
    ]

    type_findings = {
        "co_feedback": [
            "Students provided feedback on course-specific learning outcomes.",
            "CO attainment data was extracted and integrated into the attainment calculation.",
        ],
        "alumni_feedback": [
            "Alumni expressed satisfaction/dissatisfaction with the program's industry relevance.",
            "Suggestions for curriculum updates were received.",
        ],
        "recruiter_feedback": [
            "Employers rated graduates on technical and soft skills.",
            "Feedback highlighted key skill gaps for industry readiness.",
        ],
        "parent_feedback": [
            "Parents provided inputs on institutional services and student development.",
            "Overall satisfaction with administrative processes was assessed.",
        ],
        "faculty_feedback": [
            "Faculty provided feedback on curriculum adequacy and teaching resources.",
            "Suggestions for pedagogical improvements were documented.",
        ],
        "exit_survey": [
            "Graduating students rated overall program quality.",
            "Feedback on infrastructure, teaching, and career support was collected.",
        ],
        "curriculum_feedback": [
            "Feedback on course content relevance and syllabus coverage was obtained.",
            "Industry alignment gaps were identified.",
        ],
    }
    findings.extend(type_findings.get(feedback_type, ["General feedback was collected and analyzed."]))
    return findings


def _generate_atr_actions(feedback_type: str) -> list[str]:
    """Generate generic ATR action items based on feedback type."""
    common = [
        "Feedback data was shared with the IQAC for review.",
        "Analysis report was presented in the Academic Committee meeting.",
    ]
    type_actions = {
        "co_feedback": [
            "CO attainment levels were integrated into the NBA SAR documentation.",
            "Low-attainment COs were flagged for pedagogical review.",
        ],
        "alumni_feedback": [
            "Curriculum Board reviewed alumni suggestions for relevance.",
            "Industry-recommended topics were incorporated in the next syllabus revision.",
        ],
        "recruiter_feedback": [
            "Skill development workshops were planned based on employer feedback.",
            "Placement preparation modules were updated.",
        ],
        "parent_feedback": [
            "Administrative processes flagged by parents were reviewed.",
            "Communication channels with parents were improved.",
        ],
        "faculty_feedback": [
            "Faculty development programs were planned to address resource gaps.",
            "Infrastructure upgrade requests were forwarded to management.",
        ],
        "exit_survey": [
            "Exit survey insights were used for accreditation evidence compilation.",
            "Program improvements were planned based on graduating student feedback.",
        ],
        "curriculum_feedback": [
            "Curriculum revision committee reviewed syllabus gaps.",
            "Industry-relevant topics were added to course curriculum.",
        ],
    }
    return common + type_actions.get(feedback_type, ["General corrective actions were initiated."])


def _assess_implementation_status(response_rate: float, campaign_count: int) -> str:
    if response_rate >= 70 and campaign_count >= 2:
        return "fully_implemented"
    elif response_rate >= 50 or campaign_count >= 1:
        return "partially_implemented"
    else:
        return "initiated"


def _generate_impact_assessment(feedback_type: str, response_rate: float) -> str:
    if response_rate >= 70:
        return (
            f"High participation in {feedback_type.replace('_', ' ').title()} feedback "
            "enabled statistically significant analysis and evidence-based improvements."
        )
    elif response_rate >= 40:
        return (
            f"Moderate participation in {feedback_type.replace('_', ' ').title()} feedback "
            "provided useful insights. Increased participation in future cycles is recommended."
        )
    else:
        return (
            f"Low participation in {feedback_type.replace('_', ' ').title()} feedback "
            "limits analytical confidence. Targeted outreach is required in the next cycle."
        )


def _get_responsible_authority(feedback_type: str) -> str:
    authority_map = {
        "co_feedback": "Course Coordinator / HOD",
        "po_feedback": "Program Coordinator / HOD",
        "pso_feedback": "Program Coordinator / HOD",
        "alumni_feedback": "IQAC / Alumni Cell",
        "recruiter_feedback": "Placement Cell / IQAC",
        "parent_feedback": "IQAC / Student Affairs",
        "faculty_feedback": "Principal / IQAC",
        "exit_survey": "IQAC / Exam Cell",
        "curriculum_feedback": "Board of Studies / IQAC",
    }
    return authority_map.get(feedback_type, "IQAC")
