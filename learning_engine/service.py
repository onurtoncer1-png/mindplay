"""Provider-neutral activity orchestration with a deterministic fallback.

A future model adapter can implement ActivityProvider without changing the
learning engine or client contract. Provider output is always treated as
untrusted and validated before it can reach the learner.
"""
from __future__ import annotations

from typing import Any, Mapping, Protocol

from .engine import Activity, Question, generate_fallback_activity, validate_activity


class ActivityProvider(Protocol):
    def generate_activity(self, *, topic_id: str, level: str, locale: str) -> Mapping[str, Any]:
        """Return an untrusted activity payload matching the learning contract."""


def _to_activity(payload: Mapping[str, Any]) -> Activity:
    validate_activity(payload)
    questions = tuple(
        Question(
            prompt=item["prompt"],
            choices=tuple(item["choices"]),
            correct_index=item["correct_index"],
            explanation=item["explanation"],
        )
        for item in payload["questions"]
    )
    activity_id = payload.get("activity_id")
    if not isinstance(activity_id, str) or not activity_id.strip() or len(activity_id) > 120:
        raise ValueError("Etkinlik kimliği geçersiz.")
    objective = payload.get("learning_objective")
    if not isinstance(objective, str) or not objective.strip() or len(objective) > 500:
        raise ValueError("Öğrenme hedefi geçersiz.")
    return Activity(
        activity_id=activity_id,
        topic_id=payload["topic_id"],
        level=payload["level"],
        learning_objective=objective,
        questions=questions,
    )


def create_activity(
    topic_id: str,
    level: str,
    *,
    provider: ActivityProvider | None = None,
    locale: str = "tr-TR",
) -> tuple[Activity, str]:
    """Create an activity and report 'provider' or 'fallback' as its origin.

    No provider is called unless explicitly injected by the server. Any
    provider error or invalid output falls back to the deterministic bank.
    """
    if provider is None:
        return generate_fallback_activity(topic_id, level), "fallback"
    try:
        payload = provider.generate_activity(topic_id=topic_id, level=level, locale=locale)
        return _to_activity(payload), "provider"
    except Exception:
        return generate_fallback_activity(topic_id, level), "fallback"
