"""
AI Service — AI-powered insights using OpenAI or Gemini for AccrediFlow.

Generates structured insights (strengths, weaknesses, recommendations,
NBA relevance) for feedback campaigns. Uses a 24-hour Redis/MongoDB cache.
Falls back to a static template when AI is disabled.
"""
import json
from datetime import datetime, timedelta
from typing import Any, Optional

import structlog
from bson import ObjectId

from app.core.config import settings
from app.models.ai_insights_cache import AIInsightsCache
from app.models.feedback_campaign import FeedbackCampaign
from app.models.feedback_template import FeedbackType

logger = structlog.get_logger()

CACHE_TTL_HOURS = 24


# ── Public API ─────────────────────────────────────────────────────────────────

async def generate_campaign_insights(
    campaign_id: str,
    feedback_type: str,
    analytics_data: dict[str, Any],
) -> dict[str, Any]:
    """
    Generate AI-powered insights for a campaign.

    Returns a structured dict with:
    - strengths: list[str]
    - weaknesses: list[str]
    - recommendations: list[str]
    - nba_relevance: dict
    - summary: str
    - provider: str
    - generated_at: str

    If AI_PROVIDER is 'disabled', returns a static template.
    Results are cached for 24 hours in AIInsightsCache.
    """
    # Check cache first
    cached = await get_cached_insights(campaign_id)
    if cached:
        logger.info("ai_insights_cache_hit", campaign_id=campaign_id)
        return cached

    provider = settings.AI_PROVIDER.lower()

    if provider == "disabled" or not provider:
        insights = _build_static_insights(feedback_type, analytics_data)
        insights["provider"] = "disabled"
        insights["model"] = "static"
    elif provider == "openai":
        insights = await _generate_openai_insights(feedback_type, analytics_data)
    elif provider == "gemini":
        insights = await _generate_gemini_insights(feedback_type, analytics_data)
    else:
        logger.warning("unknown_ai_provider", provider=provider)
        insights = _build_static_insights(feedback_type, analytics_data)
        insights["provider"] = "disabled"
        insights["model"] = "static"

    insights["generated_at"] = datetime.utcnow().isoformat()
    insights["campaign_id"] = campaign_id

    # Persist to cache
    await _save_insights_cache(campaign_id, insights)

    logger.info(
        "ai_insights_generated",
        campaign_id=campaign_id,
        provider=insights.get("provider"),
    )
    return insights


async def get_cached_insights(campaign_id: str) -> Optional[dict[str, Any]]:
    """
    Return cached AI insights for a campaign if not expired.
    Returns None if no valid cache entry exists.
    """
    try:
        record = await AIInsightsCache.find_one({"campaign_id": campaign_id})
        if not record:
            return None
        if record.expires_at < datetime.utcnow():
            await record.delete()
            logger.info("ai_insights_cache_expired", campaign_id=campaign_id)
            return None
        return {**record.insights, "provider": record.provider, "model": record.model}
    except Exception as exc:
        logger.warning("ai_insights_cache_read_error", campaign_id=campaign_id, error=str(exc))
        return None


async def invalidate_insights(campaign_id: str) -> bool:
    """
    Delete the cached insights for a campaign.
    Returns True if a record was deleted, False if none existed.
    """
    try:
        record = await AIInsightsCache.find_one({"campaign_id": campaign_id})
        if record:
            await record.delete()
            logger.info("ai_insights_invalidated", campaign_id=campaign_id)
            return True
        return False
    except Exception as exc:
        logger.error("ai_insights_invalidate_error", campaign_id=campaign_id, error=str(exc))
        return False


# ── OpenAI Implementation ──────────────────────────────────────────────────────

async def _generate_openai_insights(
    feedback_type: str,
    analytics_data: dict[str, Any],
) -> dict[str, Any]:
    """Call OpenAI API to generate structured insights."""
    try:
        import openai  # type: ignore

        client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        prompt = _build_prompt(feedback_type, analytics_data)

        response = await client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an expert accreditation analyst specializing in NBA (National Board "
                        "of Accreditation) and NAAC (National Assessment and Accreditation Council) "
                        "frameworks for Indian engineering institutions. "
                        "Always respond with valid JSON only, no markdown fences."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
            max_tokens=1500,
            response_format={"type": "json_object"},
        )

        raw = response.choices[0].message.content or "{}"
        parsed = json.loads(raw)
        parsed["provider"] = "openai"
        parsed["model"] = settings.OPENAI_MODEL
        return _normalize_insights(parsed)

    except ImportError:
        logger.error("openai_package_not_installed")
        return {**_build_static_insights(feedback_type, analytics_data), "provider": "openai_error", "model": "none"}
    except Exception as exc:
        logger.error("openai_insights_error", error=str(exc))
        return {**_build_static_insights(feedback_type, analytics_data), "provider": "openai_error", "model": "none"}


# ── Gemini Implementation ──────────────────────────────────────────────────────

async def _generate_gemini_insights(
    feedback_type: str,
    analytics_data: dict[str, Any],
) -> dict[str, Any]:
    """Call Google Gemini API to generate structured insights."""
    try:
        import google.generativeai as genai  # type: ignore

        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = genai.GenerativeModel(
            model_name=settings.GEMINI_MODEL,
            generation_config={"temperature": 0.3, "max_output_tokens": 1500},
        )

        prompt = _build_prompt(feedback_type, analytics_data)
        full_prompt = (
            "You are an expert accreditation analyst for NBA/NAAC frameworks. "
            "Return ONLY valid JSON. No markdown fences.\n\n" + prompt
        )

        response = await model.generate_content_async(full_prompt)
        raw = response.text or "{}"

        # Strip any accidental markdown fences
        raw = raw.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip().strip("```").strip()

        parsed = json.loads(raw)
        parsed["provider"] = "gemini"
        parsed["model"] = settings.GEMINI_MODEL
        return _normalize_insights(parsed)

    except ImportError:
        logger.error("google_generativeai_package_not_installed")
        return {**_build_static_insights(feedback_type, analytics_data), "provider": "gemini_error", "model": "none"}
    except Exception as exc:
        logger.error("gemini_insights_error", error=str(exc))
        return {**_build_static_insights(feedback_type, analytics_data), "provider": "gemini_error", "model": "none"}


# ── Prompt Builder ─────────────────────────────────────────────────────────────

def _build_prompt(feedback_type: str, analytics_data: dict[str, Any]) -> str:
    """Build a context-aware prompt tailored to the feedback type."""
    context_map = {
        FeedbackType.CO_FEEDBACK: _co_feedback_prompt_context,
        FeedbackType.PO_FEEDBACK: _po_feedback_prompt_context,
        FeedbackType.PSO_FEEDBACK: _pso_feedback_prompt_context,
        FeedbackType.ALUMNI_FEEDBACK: _alumni_feedback_prompt_context,
        FeedbackType.RECRUITER_FEEDBACK: _recruiter_feedback_prompt_context,
        FeedbackType.PARENT_FEEDBACK: _parent_feedback_prompt_context,
        FeedbackType.FACULTY_FEEDBACK: _faculty_feedback_prompt_context,
        FeedbackType.EXIT_SURVEY: _exit_survey_prompt_context,
        FeedbackType.CURRICULUM_FEEDBACK: _curriculum_feedback_prompt_context,
    }

    context_fn = context_map.get(feedback_type, _generic_prompt_context)
    context_desc = context_fn()

    analytics_json = json.dumps(analytics_data, indent=2, default=str)

    return f"""
You are analyzing feedback data for an Indian engineering institution accreditation report.

Feedback Type: {feedback_type}
Context: {context_desc}

Analytics Data:
{analytics_json}

Generate a comprehensive analysis and return a JSON object with exactly these keys:
{{
  "summary": "2-3 sentence executive summary of overall findings",
  "strengths": ["list of 3-5 specific strengths observed in the data"],
  "weaknesses": ["list of 3-5 specific areas needing improvement"],
  "recommendations": ["list of 5-7 actionable, specific recommendations"],
  "nba_relevance": {{
    "criterion": "NBA Criterion number and name this maps to",
    "compliance_status": "compliant | partially_compliant | non_compliant",
    "key_observations": ["2-3 NBA-specific observations"],
    "action_items": ["2-3 actions required for NBA compliance"]
  }},
  "naac_relevance": {{
    "criterion": "NAAC Criterion number this maps to",
    "key_points": ["2-3 NAAC-specific points for SSR"]
  }},
  "priority_actions": ["top 3 immediate actions ranked by importance"],
  "sentiment": "positive | neutral | negative",
  "confidence_score": 0.0
}}

Base confidence_score on data completeness (0.0-1.0).
All string values must be specific, actionable, and relevant to the data provided.
"""


def _co_feedback_prompt_context() -> str:
    return (
        "Course Outcome (CO) feedback measures student attainment of learning objectives "
        "for a specific subject. Maps to NBA Criterion 3 (Course Outcomes and Program Outcomes). "
        "Focus on CO attainment levels, gap analysis, and improvement strategies."
    )


def _po_feedback_prompt_context() -> str:
    return (
        "Program Outcome (PO) feedback assesses graduate attributes across the full program. "
        "Maps to NBA Criterion 3 (Program Outcomes) and Criterion 2 (Program Educational Objectives). "
        "Focus on PO attainment percentages vs targets, gaps, and curriculum alignment."
    )


def _pso_feedback_prompt_context() -> str:
    return (
        "Program Specific Outcome (PSO) feedback evaluates discipline-specific competencies. "
        "Relevant to NBA Criterion 3 (PSO attainment) and SAR documentation. "
        "Focus on PSO gaps and alignment with industry needs."
    )


def _alumni_feedback_prompt_context() -> str:
    return (
        "Alumni feedback provides indirect assessment of program quality from graduates. "
        "Maps to NBA Criterion 3 (indirect attainment) and NAAC Criterion 1.4. "
        "Focus on graduate satisfaction, industry readiness, and curriculum relevance."
    )


def _recruiter_feedback_prompt_context() -> str:
    return (
        "Recruiter/employer feedback assesses graduate employability and industry readiness. "
        "Relevant to NBA Criterion 3 (indirect attainment) and NAAC Criterion 5.2. "
        "Focus on skill gaps, professional competency, and placement quality."
    )


def _parent_feedback_prompt_context() -> str:
    return (
        "Parent feedback provides perspective on institution quality and student development. "
        "Relevant to NAAC Criterion 1.4 (stakeholder feedback). "
        "Focus on institutional services, communication, and overall satisfaction."
    )


def _faculty_feedback_prompt_context() -> str:
    return (
        "Faculty feedback on curriculum, infrastructure, and academic processes. "
        "Relevant to NAAC Criterion 2 (Teaching-Learning) and NBA Criterion 5 (Faculty). "
        "Focus on teaching effectiveness, resource adequacy, and process improvements."
    )


def _exit_survey_prompt_context() -> str:
    return (
        "Exit survey from graduating students captures overall program experience. "
        "Relevant to NAAC Criterion 1.4 and NBA Criterion 2 (PEO alignment). "
        "Focus on program satisfaction, career readiness, and institutional recommendations."
    )


def _curriculum_feedback_prompt_context() -> str:
    return (
        "Curriculum feedback evaluates course content, structure, and industry relevance. "
        "Relevant to NBA Criterion 4 (Curriculum Design) and NAAC Criterion 1.1. "
        "Focus on curriculum gaps, industry alignment, and syllabus coverage."
    )


def _generic_prompt_context() -> str:
    return (
        "General institutional feedback for accreditation purposes. "
        "Analyze for strengths, weaknesses, and accreditation compliance."
    )


# ── Normalization ──────────────────────────────────────────────────────────────

def _normalize_insights(parsed: dict[str, Any]) -> dict[str, Any]:
    """Ensure all required keys are present with correct types."""
    return {
        "summary": str(parsed.get("summary", "No summary available.")),
        "strengths": list(parsed.get("strengths", [])),
        "weaknesses": list(parsed.get("weaknesses", [])),
        "recommendations": list(parsed.get("recommendations", [])),
        "nba_relevance": dict(parsed.get("nba_relevance", {})),
        "naac_relevance": dict(parsed.get("naac_relevance", {})),
        "priority_actions": list(parsed.get("priority_actions", [])),
        "sentiment": str(parsed.get("sentiment", "neutral")),
        "confidence_score": float(parsed.get("confidence_score", 0.5)),
        "provider": str(parsed.get("provider", "unknown")),
        "model": str(parsed.get("model", "unknown")),
    }


# ── Static Fallback ────────────────────────────────────────────────────────────

def _build_static_insights(
    feedback_type: str,
    analytics_data: dict[str, Any],
) -> dict[str, Any]:
    """
    Build static insights template when AI provider is disabled.
    Uses analytics_data to generate meaningful (non-trivial) content.
    """
    response_rate = analytics_data.get("response_rate", analytics_data.get("overall_response_rate", 0))
    avg_attainment = analytics_data.get("avg_attainment", analytics_data.get("avg_po_attainment", 0))
    total_responses = analytics_data.get("total_responses", 0)
    gap_count = analytics_data.get("gap_pos", 0)

    rate_desc = "excellent" if response_rate >= 80 else ("good" if response_rate >= 60 else "needs improvement")
    attainment_desc = "above target" if avg_attainment >= 60 else "below target"

    strengths = [
        f"Response rate of {response_rate:.1f}% indicates {rate_desc} stakeholder engagement.",
        f"Average attainment of {avg_attainment:.1f}% is {attainment_desc}.",
        "Systematic feedback collection process is in place.",
    ]
    if total_responses >= 30:
        strengths.append("Sufficient sample size for statistically significant analysis.")

    weaknesses = [
        "Regular follow-up mechanisms for low-response campaigns need strengthening.",
        "Stakeholder awareness about feedback importance requires improvement.",
    ]
    if gap_count > 0:
        weaknesses.append(f"{gap_count} outcomes are below target and require focused attention.")

    recommendations = [
        "Implement automated reminder emails for non-respondents 3, 7, and 14 days after campaign launch.",
        "Conduct targeted sensitization sessions to improve respondent participation.",
        "Establish a closed-loop Action Taken Report (ATR) mechanism for each feedback cycle.",
        "Cross-reference feedback outcomes with direct assessment data for triangulation.",
        "Schedule quarterly review meetings to track attainment improvement progress.",
        "Document all corrective actions in the NBA/NAAC portfolio for compliance evidence.",
        "Benchmark attainment levels against peer institutions for continuous improvement.",
    ]

    nba_criterion = _get_nba_criterion(feedback_type)
    naac_criterion = _get_naac_criterion(feedback_type)

    nba_compliance = (
        "compliant" if avg_attainment >= 60 else
        ("partially_compliant" if avg_attainment >= 50 else "non_compliant")
    )

    return {
        "summary": (
            f"Analysis of {feedback_type.replace('_', ' ').title()} data reveals a response rate of "
            f"{response_rate:.1f}% with an average attainment of {avg_attainment:.1f}%. "
            f"{'Overall performance meets NBA targets.' if avg_attainment >= 60 else 'Targeted interventions are recommended to meet NBA targets.'}"
        ),
        "strengths": strengths,
        "weaknesses": weaknesses,
        "recommendations": recommendations,
        "nba_relevance": {
            "criterion": nba_criterion,
            "compliance_status": nba_compliance,
            "key_observations": [
                f"Current attainment level of {avg_attainment:.1f}% {'meets' if avg_attainment >= 60 else 'does not meet'} the NBA threshold of 60%.",
                "Feedback data contributes to indirect attainment calculation.",
                "Documented evidence is required for SAR submission.",
            ],
            "action_items": [
                "Ensure attainment records are archived with supporting evidence.",
                "Prepare CO-PO mapping documentation for NBA SAR Criterion 3.",
                "Conduct gap analysis and document improvement actions.",
            ],
        },
        "naac_relevance": {
            "criterion": naac_criterion,
            "key_points": [
                "Feedback data must be included in NAAC SSR Criterion 1.4.",
                "Action Taken Reports are mandatory for each stakeholder feedback cycle.",
                f"Response rate of {response_rate:.1f}% should be documented in institutional records.",
            ],
        },
        "priority_actions": [
            "Review and close gaps in outcomes below target through curriculum interventions.",
            "Improve response rates through better stakeholder communication.",
            "Document all feedback cycles and ATRs for accreditation compliance.",
        ],
        "sentiment": "positive" if avg_attainment >= 60 and response_rate >= 60 else "neutral",
        "confidence_score": min(0.9, 0.3 + (total_responses / 100) * 0.3 + (response_rate / 100) * 0.3),
        "provider": "disabled",
        "model": "static",
    }


def _get_nba_criterion(feedback_type: str) -> str:
    criteria_map = {
        FeedbackType.CO_FEEDBACK: "Criterion 3 — Course Outcomes and Program Outcomes",
        FeedbackType.PO_FEEDBACK: "Criterion 3 — Program Outcomes",
        FeedbackType.PSO_FEEDBACK: "Criterion 3 — Program Specific Outcomes",
        FeedbackType.ALUMNI_FEEDBACK: "Criterion 3 — Indirect Attainment (Alumni)",
        FeedbackType.RECRUITER_FEEDBACK: "Criterion 3 — Indirect Attainment (Employer)",
        FeedbackType.PARENT_FEEDBACK: "Criterion 2 — PEO & Stakeholder Alignment",
        FeedbackType.FACULTY_FEEDBACK: "Criterion 5 — Faculty Contributions",
        FeedbackType.EXIT_SURVEY: "Criterion 2 — PEO Attainment Assessment",
        FeedbackType.CURRICULUM_FEEDBACK: "Criterion 4 — Curriculum Design & Review",
    }
    return criteria_map.get(feedback_type, "Criterion 3 — Attainment Assessment")


def _get_naac_criterion(feedback_type: str) -> str:
    criteria_map = {
        FeedbackType.CO_FEEDBACK: "Criterion 1 — Curricular Aspects (1.4 Feedback System)",
        FeedbackType.ALUMNI_FEEDBACK: "Criterion 1.4 — Feedback from Alumni",
        FeedbackType.RECRUITER_FEEDBACK: "Criterion 5.2 — Student Progression (Placement)",
        FeedbackType.PARENT_FEEDBACK: "Criterion 1.4 — Feedback from Parents",
        FeedbackType.FACULTY_FEEDBACK: "Criterion 2 — Teaching-Learning & Evaluation",
        FeedbackType.EXIT_SURVEY: "Criterion 1.4 — Feedback from Students",
        FeedbackType.CURRICULUM_FEEDBACK: "Criterion 1.1 — Curriculum Planning & Implementation",
    }
    return criteria_map.get(feedback_type, "Criterion 1.4 — Feedback System")


# ── Cache Persistence ──────────────────────────────────────────────────────────

async def _save_insights_cache(campaign_id: str, insights: dict[str, Any]) -> None:
    """Save or update the AIInsightsCache record for a campaign."""
    try:
        # Try to get campaign institution_id
        institution_id = insights.get("institution_id", "")
        try:
            campaign = await FeedbackCampaign.get(ObjectId(campaign_id))
            institution_id = campaign.institution_id if campaign else institution_id
        except Exception:
            pass

        expires_at = datetime.utcnow() + timedelta(hours=CACHE_TTL_HOURS)

        existing = await AIInsightsCache.find_one({"campaign_id": campaign_id})
        if existing:
            existing.insights = {k: v for k, v in insights.items() if k not in ("provider", "model")}
            existing.provider = insights.get("provider", "unknown")
            existing.model = insights.get("model", "unknown")
            existing.generated_at = datetime.utcnow()
            existing.expires_at = expires_at
            existing.raw_response = None
            await existing.save()
        else:
            cache_record = AIInsightsCache(
                campaign_id=campaign_id,
                institution_id=institution_id,
                provider=insights.get("provider", "unknown"),
                model=insights.get("model", "unknown"),
                insights={k: v for k, v in insights.items() if k not in ("provider", "model", "campaign_id")},
                generated_at=datetime.utcnow(),
                expires_at=expires_at,
            )
            await cache_record.insert()

    except Exception as exc:
        logger.error("ai_insights_cache_save_error", campaign_id=campaign_id, error=str(exc))
