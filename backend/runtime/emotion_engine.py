from __future__ import annotations

import re


def _normalize_label(value: object) -> str | None:
    if not isinstance(value, str):
        return None

    normalized = value.strip().lower()
    return normalized or None


def _normalize_labels(values: object) -> list[str]:
    if isinstance(values, str):
        candidates = values.split(",")
    elif isinstance(values, (list, tuple, set)):
        candidates = values
    else:
        return []

    labels = []
    for value in candidates:
        normalized = _normalize_label(value)
        if normalized:
            labels.append(normalized)
    return labels


def _schema_labels(emotion_schema: dict) -> list[str]:
    labels = _normalize_labels(emotion_schema.get("labels", []))
    return labels or ["neutral"]


def _effective_allowed(npc: dict, emotion_schema: dict) -> list[str]:
    npc_allowed = _normalize_labels(npc.get("emotion_range"))
    schema_allowed = _schema_labels(emotion_schema)

    if not npc_allowed:
        return schema_allowed

    allowed = [label for label in npc_allowed if label in schema_allowed]
    return allowed or schema_allowed


def _allowed(npc: dict) -> list[str]:
    allowed = _normalize_labels(npc.get("emotion_range"))
    return allowed or ["neutral"]


def _clamp(emotion: object, allowed: list[str]) -> str:
    normalized = _normalize_label(emotion)
    if normalized in allowed:
        return normalized
    return allowed[0]


def _message_tokens(message: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", message.lower()))


def pre_hint(
    message: str,
    npc: dict,
    route: dict,
    last_emotion: str | None,
    emotion_schema: dict,
) -> dict:
    allowed = _effective_allowed(npc, emotion_schema)
    selected = _normalize_label(npc.get("baseline_emotion")) or allowed[0]
    message_tokens = _message_tokens(message)

    if message_tokens & {"hello", "hi", "hey", "thanks", "thank"} and "friendly" in allowed:
        selected = "friendly"

    if route.get("slot") == "small_talk":
        selected = _normalize_label(last_emotion) or selected

    selected = _clamp(selected, allowed)

    return {
        "emotion_hint": selected,
        "style_hooks": {"tone": selected},
    }


def post_infer(text: str, draft_emotion: str, npc: dict) -> dict:
    del text

    emotion = _clamp(draft_emotion, _allowed(npc))

    return {
        "emotion": emotion,
        "confidence": 0.7,
    }
