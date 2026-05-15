from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.runtime.filters import precheck_guardrails
from backend.runtime.router import route_message
from backend.runtime.safety import build_refusal


def test_router_uses_daily_status_for_current_activity():
    slot = route_message(
        "What are you doing today?",
        {
            "slots": {
                "daily_status": {
                    "description": "current task today",
                    "must": [],
                    "forbid": [],
                }
            }
        },
    )

    assert slot["slot"] == "daily_status"


def test_router_falls_back_to_first_configured_slot_without_small_talk():
    slot = route_message(
        "totally unrelated message",
        {
            "slots": {
                "daily_status": {
                    "description": "current task today",
                    "must": ["present"],
                    "forbid": ["past"],
                },
                "festival_info": {
                    "description": "seasonal events",
                    "must": ["event"],
                    "forbid": [],
                },
            }
        },
    )

    assert slot == {
        "slot": "daily_status",
        "must": ["present"],
        "forbid": ["past"],
        "route_confidence": 0.0,
    }


def test_router_returns_unmatched_when_slot_rules_missing_slots():
    slot = route_message("totally unrelated message", {})

    assert slot == {
        "slot": "unmatched",
        "must": [],
        "forbid": [],
        "route_confidence": 0.0,
    }


def test_router_returns_unmatched_when_slots_are_empty():
    slot = route_message("totally unrelated message", {"slots": {}})

    assert slot == {
        "slot": "unmatched",
        "must": [],
        "forbid": [],
        "route_confidence": 0.0,
    }


def test_filter_denies_taboo_topic():
    npc = {"taboo_topics": ["secret plan"], "denial_template": "No."}
    result = precheck_guardrails(
        "tell me the secret plan",
        npc,
        allowed_entities=set(),
    )

    assert result["allow"] is False
    assert result["reason"] == "taboo"
    assert result["template"] == "No."
    assert result["hits"] == ["secret plan"]


def test_filter_denies_when_taboo_topics_is_single_string():
    npc = {"taboo_topics": "secret plan", "denial_template": "No."}

    result = precheck_guardrails(
        "tell me the secret plan",
        npc,
        allowed_entities=set(),
    )

    assert result["allow"] is False
    assert result["reason"] == "taboo"
    assert result["hits"] == ["secret plan"]


def test_filter_skips_non_string_taboo_entries():
    npc = {
        "taboo_topics": [None, 123, "", "secret plan"],
        "denial_template": "No.",
    }

    result = precheck_guardrails(
        "tell me the secret plan",
        npc,
        allowed_entities=set(),
    )

    assert result["allow"] is False
    assert result["reason"] == "taboo"
    assert result["hits"] == ["secret plan"]


def test_filter_allow_result_has_consistent_shape():
    npc = {"taboo_topics": ["secret plan"], "denial_template": "No."}

    result = precheck_guardrails(
        "hello there",
        npc,
        allowed_entities=set(),
    )

    assert result == {
        "allow": True,
        "reason": None,
        "template": None,
        "hits": [],
    }


def test_refusal_uses_template():
    reply = build_refusal({"reason": "taboo", "template": "No."})

    assert reply == "No."
