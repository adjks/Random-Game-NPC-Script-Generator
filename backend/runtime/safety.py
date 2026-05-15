from __future__ import annotations


def build_refusal(deny: dict) -> str:
    template = deny.get("template")
    if template:
        return template

    reason = deny.get("reason")
    if reason == "taboo":
        return "I would rather not talk about that."
    if reason == "secret":
        return "I cannot share that."
    return "I cannot help with that."
