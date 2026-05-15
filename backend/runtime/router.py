from __future__ import annotations

import re


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def route_message(message: str, slot_rules: dict) -> dict:
    slots = slot_rules.get("slots", {})
    message_tokens = _tokens(message)

    if not slots:
        return {
            "slot": "unmatched",
            "must": [],
            "forbid": [],
            "route_confidence": 0.0,
        }

    fallback_slot = "small_talk"
    fallback_rule = {}
    if "small_talk" in slots:
        fallback_slot = "small_talk"
        fallback_rule = slots["small_talk"]
    else:
        fallback_slot, fallback_rule = next(iter(slots.items()))

    best_slot = fallback_slot
    best_rule = fallback_rule
    best_score = 0.0

    for slot_name, rule in slots.items():
        slot_tokens = _tokens(slot_name)
        slot_tokens.update(_tokens(rule.get("description", "")))
        if not slot_tokens:
            score = 0.0
        else:
            score = len(message_tokens & slot_tokens) / len(slot_tokens)

        if score > best_score:
            best_slot = slot_name
            best_rule = rule
            best_score = score

    return {
        "slot": best_slot,
        "must": list(best_rule.get("must", [])),
        "forbid": list(best_rule.get("forbid", [])),
        "route_confidence": best_score,
    }
