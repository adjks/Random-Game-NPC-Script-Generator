from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.runtime.emotion_engine import post_infer, pre_hint


def test_pre_hint_prefers_baseline_when_no_trigger():
    result = pre_hint(
        message="same old day",
        npc={"baseline_emotion": "serious", "emotion_range": ["neutral", "serious"]},
        route={"slot": "small_talk"},
        last_emotion=None,
        emotion_schema={"labels": ["neutral", "serious"]},
    )

    assert result["emotion_hint"] == "serious"


def test_post_infer_clamps_to_allowed_range():
    result = post_infer(
        "That is wonderful!",
        "cheerful",
        {"emotion_range": ["neutral", "serious"]},
    )

    assert result["emotion"] == "neutral"


def test_pre_hint_falls_back_to_schema_labels_when_emotion_range_empty():
    result = pre_hint(
        message="same old day",
        npc={"baseline_emotion": "serious", "emotion_range": []},
        route={"slot": "small_talk"},
        last_emotion=None,
        emotion_schema={"labels": ["neutral", "serious"]},
    )

    assert result["emotion_hint"] == "serious"


def test_pre_hint_normalizes_comma_separated_emotion_range():
    result = pre_hint(
        message="same old day",
        npc={"baseline_emotion": " Serious ", "emotion_range": " neutral , serious "},
        route={"slot": "small_talk"},
        last_emotion=None,
        emotion_schema={"labels": ["neutral", "serious"]},
    )

    assert result["emotion_hint"] == "serious"


def test_pre_hint_prefers_last_emotion_during_small_talk():
    result = pre_hint(
        message="hello there",
        npc={"baseline_emotion": "neutral", "emotion_range": ["neutral", "friendly"]},
        route={"slot": "small_talk"},
        last_emotion=" Friendly ",
        emotion_schema={"labels": ["neutral", "friendly"]},
    )

    assert result["emotion_hint"] == "friendly"


def test_pre_hint_avoids_false_positive_greeting_tokens():
    result = pre_hint(
        message="highlight thanksgiving plans",
        npc={"baseline_emotion": "serious", "emotion_range": ["serious", "friendly"]},
        route={"slot": "quest"},
        last_emotion=None,
        emotion_schema={"labels": ["serious", "friendly"]},
    )

    assert result["emotion_hint"] == "serious"


def test_pre_hint_clamps_to_schema_when_npc_range_drifts():
    result = pre_hint(
        message="same old day",
        npc={"baseline_emotion": "serious", "emotion_range": ["serious", "mysterious"]},
        route={"slot": "quest"},
        last_emotion=None,
        emotion_schema={"labels": ["neutral", "serious"]},
    )

    assert result["emotion_hint"] == "serious"


def test_post_infer_normalizes_draft_emotion():
    result = post_infer(
        "That is wonderful!",
        " Serious ",
        {"emotion_range": " neutral , serious "},
    )

    assert result["emotion"] == "serious"
