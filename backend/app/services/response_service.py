from datetime import datetime
from typing import Optional

import structlog

from app.core.exceptions import ValidationError
from app.models.feedback_campaign import FeedbackCampaign
from app.models.feedback_response import FeedbackResponse, ResponseStatus
from app.models.feedback_token import FeedbackToken
from app.schemas.response import AnswerSchema, FeedbackSubmitRequest

logger = structlog.get_logger()


async def submit_response(
    token: FeedbackToken,
    campaign: FeedbackCampaign,
    body: FeedbackSubmitRequest,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> FeedbackResponse:
    _validate_answers(body.answers, campaign.resolved_sections)

    answers_data = [a.model_dump() for a in body.answers]
    co_scores, po_scores, pso_scores = _extract_outcome_scores(body.answers)

    response = FeedbackResponse(
        campaign_id=str(campaign.id),
        token_id=str(token.id),
        institution_id=campaign.institution_id,
        respondent_id=token.respondent_id,
        respondent_type=token.respondent_type,
        is_anonymous=body.is_anonymous,
        submitted_at=datetime.utcnow(),
        submission_ip=ip_address,
        user_agent=user_agent,
        completion_time_seconds=body.completion_time_seconds,
        answers=answers_data,
        co_scores=co_scores,
        po_scores=po_scores,
        pso_scores=pso_scores,
        status=ResponseStatus.COMPLETE,
    )
    await response.insert()

    from app.services.token_service import mark_token_submitted
    await mark_token_submitted(token, ip_address, user_agent)

    from app.services.campaign_service import update_campaign_stats_on_response
    await update_campaign_stats_on_response(str(campaign.id))

    logger.info(
        "response_submitted",
        campaign_id=str(campaign.id),
        token_id=str(token.id),
        answers=len(answers_data),
    )
    return response


def _validate_answers(
    answers: list[AnswerSchema],
    resolved_sections: list[dict],
) -> None:
    required_question_ids: set[str] = set()
    submitted_question_ids: set[str] = {a.question_id for a in answers}

    for section in resolved_sections:
        for q in section.get("questions", []):
            if q.get("is_required", True):
                required_question_ids.add(q["question_id"])

    missing = required_question_ids - submitted_question_ids
    if missing:
        raise ValidationError(
            f"Missing required answers for {len(missing)} question(s)"
        )

    # Validate rating values
    for answer in answers:
        if answer.question_type == "rating_scale" and answer.value_number is not None:
            question = _find_question(answer.question_id, resolved_sections)
            if question:
                scale = question.get("scale", {})
                min_v = scale.get("min", 1)
                max_v = scale.get("max", 5)
                if not (min_v <= answer.value_number <= max_v):
                    raise ValidationError(
                        f"Rating {answer.value_number} out of range [{min_v}-{max_v}]"
                    )


def _find_question(question_id: str, sections: list[dict]) -> Optional[dict]:
    for section in sections:
        for q in section.get("questions", []):
            if q["question_id"] == question_id:
                return q
    return None


def _extract_outcome_scores(
    answers: list[AnswerSchema],
) -> tuple[list[dict], list[dict], list[dict]]:
    co_scores = []
    po_scores = []
    pso_scores = []

    for answer in answers:
        if answer.co_id and answer.value_number is not None:
            co_scores.append({
                "co_id": answer.co_id,
                "score": answer.value_number,
                "max_score": 5.0,
            })
        if answer.po_id and answer.value_number is not None:
            po_scores.append({
                "po_id": answer.po_id,
                "score": answer.value_number,
                "max_score": 5.0,
            })
        if answer.pso_id and answer.value_number is not None:
            pso_scores.append({
                "pso_id": answer.pso_id,
                "score": answer.value_number,
                "max_score": 5.0,
            })

    return co_scores, po_scores, pso_scores


async def get_campaign_responses(
    campaign_id: str,
    page: int = 1,
    per_page: int = 50,
) -> tuple[list[FeedbackResponse], int]:
    skip = (page - 1) * per_page
    query = {"campaign_id": campaign_id}
    total = await FeedbackResponse.find(query).count()
    items = (
        await FeedbackResponse.find(query)
        .sort([("submitted_at", -1)])
        .skip(skip)
        .limit(per_page)
        .to_list()
    )
    return items, total
