from __future__ import annotations


def _normalize_taboo_topics(raw_topics: object) -> list[str]:
    if isinstance(raw_topics, str):
        topic = raw_topics.strip()
        return [topic] if topic else []

    if isinstance(raw_topics, (list, tuple, set)):
        topics = []
        for topic in raw_topics:
            if isinstance(topic, str):
                normalized = topic.strip()
                if normalized:
                    topics.append(normalized)
        return topics

    return []


def precheck_guardrails(message: str, npc: dict, allowed_entities: set[str]) -> dict:
    del allowed_entities

    lowered_message = message.lower()
    hits = []
    for taboo in _normalize_taboo_topics(npc.get("taboo_topics", [])):
        if taboo.lower() in lowered_message:
            hits.append(taboo)

    if hits:
        return {
            "allow": False,
            "reason": "taboo",
            "template": npc.get("denial_template"),
            "hits": hits,
        }

    return {
        "allow": True,
        "reason": None,
        "template": None,
        "hits": [],
    }
