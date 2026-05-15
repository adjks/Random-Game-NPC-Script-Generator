from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.memory.store import MemoryStore
from backend.town.relationship_manager import RelationshipManager


def test_relationship_updates_and_persists(tmp_path: Path):
    store = MemoryStore(tmp_path / "town.db", short_limit=10)
    manager = RelationshipManager(store)

    state = manager.update(
        "P1", "SV001", message="thanks", emotion="friendly", denied=False
    )
    loaded = manager.get("P1", "SV001")

    assert state["score"] == 2
    assert state["level"] == "acquaintance"
    assert state["last_delta"] == 2
    assert state["reason"] == "friendly interaction"
    assert loaded["score"] == 2


def test_relationship_denial_decreases_score(tmp_path: Path):
    store = MemoryStore(tmp_path / "town.db", short_limit=10)
    manager = RelationshipManager(store)

    state = manager.update(
        "P1", "SV001", message="thanks", emotion="friendly", denied=True
    )

    assert state["score"] == -1
    assert state["level"] == "stranger"
    assert state["last_delta"] == -1
    assert state["reason"] == "guardrail refusal"


def test_relationship_clamps_score_bounds(tmp_path: Path):
    store = MemoryStore(tmp_path / "town.db", short_limit=10)
    manager = RelationshipManager(store)
    store.save_relationship("P1", "SV001", 99, "trusted", 0, "seed")

    upper = manager.update(
        "P1", "SV001", message="THANKS", emotion="neutral", denied=False
    )
    store.save_relationship("P1", "SV001", -20, "stranger", 0, "seed")
    lower = manager.update("P1", "SV001", message="", emotion=None, denied=True)

    assert upper["score"] == 100
    assert upper["level"] == "trusted"
    assert lower["score"] == -20
    assert lower["level"] == "stranger"


def test_relationship_normalizes_emotion_and_handles_empty_message(tmp_path: Path):
    store = MemoryStore(tmp_path / "town.db", short_limit=10)
    manager = RelationshipManager(store)

    state = manager.update(
        "P1", "SV001", message=None, emotion=" Cheerful ", denied=False
    )

    assert state["score"] == 2
    assert state["reason"] == "friendly interaction"
