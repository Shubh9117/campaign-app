"""
MongoDB aggregation pipelines for feedback analytics and attainment computation.
All pipelines return Motor cursor results — call .to_list() on them.
"""
from typing import Optional


def co_attainment_pipeline(campaign_id: str) -> list[dict]:
    """Compute average CO score across all responses for a campaign."""
    return [
        {"$match": {"campaign_id": campaign_id, "status": "complete"}},
        {"$unwind": "$co_scores"},
        {
            "$group": {
                "_id": "$co_scores.co_id",
                "avg_score": {"$avg": "$co_scores.score"},
                "max_score": {"$first": "$co_scores.max_score"},
                "response_count": {"$sum": 1},
                "scores": {"$push": "$co_scores.score"},
            }
        },
        {
            "$project": {
                "co_id": "$_id",
                "avg_score": {"$round": ["$avg_score", 2]},
                "max_score": 1,
                "response_count": 1,
                "attainment_pct": {
                    "$round": [
                        {"$multiply": [{"$divide": ["$avg_score", "$max_score"]}, 100]},
                        2,
                    ]
                },
            }
        },
        {"$sort": {"co_id": 1}},
    ]


def po_attainment_pipeline(campaign_id: str) -> list[dict]:
    """Compute average PO score across all responses for a campaign."""
    return [
        {"$match": {"campaign_id": campaign_id, "status": "complete"}},
        {"$unwind": "$po_scores"},
        {
            "$group": {
                "_id": "$po_scores.po_id",
                "avg_score": {"$avg": "$po_scores.score"},
                "max_score": {"$first": "$po_scores.max_score"},
                "response_count": {"$sum": 1},
            }
        },
        {
            "$project": {
                "po_id": "$_id",
                "avg_score": {"$round": ["$avg_score", 2]},
                "max_score": 1,
                "response_count": 1,
                "attainment_pct": {
                    "$round": [
                        {"$multiply": [{"$divide": ["$avg_score", "$max_score"]}, 100]},
                        2,
                    ]
                },
            }
        },
        {"$sort": {"po_id": 1}},
    ]


def pso_attainment_pipeline(campaign_id: str) -> list[dict]:
    """Compute average PSO score across all responses."""
    return [
        {"$match": {"campaign_id": campaign_id, "status": "complete"}},
        {"$unwind": "$pso_scores"},
        {
            "$group": {
                "_id": "$pso_scores.pso_id",
                "avg_score": {"$avg": "$pso_scores.score"},
                "max_score": {"$first": "$pso_scores.max_score"},
                "response_count": {"$sum": 1},
            }
        },
        {
            "$project": {
                "pso_id": "$_id",
                "avg_score": {"$round": ["$avg_score", 2]},
                "max_score": 1,
                "response_count": 1,
                "attainment_pct": {
                    "$round": [
                        {"$multiply": [{"$divide": ["$avg_score", "$max_score"]}, 100]},
                        2,
                    ]
                },
            }
        },
    ]


def question_analytics_pipeline(campaign_id: str) -> list[dict]:
    """Per-question average and distribution for any feedback type."""
    return [
        {"$match": {"campaign_id": campaign_id, "status": "complete"}},
        {"$unwind": "$answers"},
        {
            "$group": {
                "_id": {
                    "question_id": "$answers.question_id",
                    "section_id": "$answers.section_id",
                    "question_type": "$answers.question_type",
                },
                "avg_value": {"$avg": "$answers.value_number"},
                "count": {"$sum": 1},
                "text_responses": {
                    "$push": {
                        "$cond": [
                            {"$ne": ["$answers.value_string", None]},
                            "$answers.value_string",
                            "$$REMOVE",
                        ]
                    }
                },
                "numeric_values": {
                    "$push": {
                        "$cond": [
                            {"$ne": ["$answers.value_number", None]},
                            "$answers.value_number",
                            "$$REMOVE",
                        ]
                    }
                },
            }
        },
        {
            "$project": {
                "question_id": "$_id.question_id",
                "section_id": "$_id.section_id",
                "question_type": "$_id.question_type",
                "avg_value": {"$round": ["$avg_value", 2]},
                "response_count": "$count",
                "text_responses": 1,
                "numeric_values": 1,
            }
        },
    ]


def response_rate_pipeline(institution_id: str, academic_year: Optional[str] = None) -> list[dict]:
    """Response rate overview across all campaigns."""
    match: dict = {"institution_id": institution_id, "is_deleted": False}
    if academic_year:
        match["academic_year"] = academic_year

    return [
        {"$match": match},
        {
            "$project": {
                "title": 1,
                "feedback_type": 1,
                "academic_year": 1,
                "status": 1,
                "total_invited": "$stats.total_invited",
                "total_responses": "$stats.total_responses",
                "response_rate": "$stats.response_rate",
            }
        },
        {"$sort": {"response_rate": -1}},
    ]


def trend_pipeline(
    program_id: str,
    attainment_type: str,
    years: list[str],
) -> list[dict]:
    """Multi-year attainment trend for a program."""
    return [
        {
            "$match": {
                "program_id": program_id,
                "attainment_type": attainment_type,
                "academic_year": {"$in": years},
            }
        },
        {"$sort": {"academic_year": 1}},
        {
            "$project": {
                "academic_year": 1,
                "attainment_type": 1,
                "po_attainments": 1,
                "co_attainments": 1,
            }
        },
    ]


def department_summary_pipeline(department_id: str, academic_year: str) -> list[dict]:
    """Aggregated campaign stats for a department."""
    return [
        {
            "$match": {
                "department_id": department_id,
                "academic_year": academic_year,
                "is_deleted": False,
            }
        },
        {
            "$group": {
                "_id": "$feedback_type",
                "total_campaigns": {"$sum": 1},
                "active_campaigns": {
                    "$sum": {"$cond": [{"$eq": ["$status", "active"]}, 1, 0]}
                },
                "avg_response_rate": {"$avg": "$stats.response_rate"},
                "total_responses": {"$sum": "$stats.total_responses"},
                "total_invited": {"$sum": "$stats.total_invited"},
            }
        },
        {"$sort": {"_id": 1}},
    ]


def respondent_type_breakdown_pipeline(campaign_id: str) -> list[dict]:
    """Breakdown of responses by respondent type."""
    return [
        {"$match": {"campaign_id": campaign_id}},
        {
            "$group": {
                "_id": "$respondent_type",
                "count": {"$sum": 1},
            }
        },
        {"$project": {"respondent_type": "$_id", "count": 1}},
        {"$sort": {"count": -1}},
    ]
