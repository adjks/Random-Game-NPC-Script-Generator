from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.memory.store import MemoryStore


def test_short_memory_is_scoped_by_player_and_npc(tmp_path: Path):
    store = MemoryStore(tmp_path / "town.db", short_limit=2)

    store.append_dialogue("P1", "SV001", "player", "hello", "neutral", "small_talk")
    store.append_dialogue("P2", "SV001", "player", "other", "neutral", "small_talk")
    store.append_dialogue("P1", "SV001", "npc", "hi", "friendly", "small_talk")

    records = store.get_short_memory("P1", "SV001")

    assert [record["text"] for record in records] == ["hello", "hi"]


def test_long_memory_round_trip(tmp_path: Path):
    store = MemoryStore(tmp_path / "town.db", short_limit=10)

    memory_id = store.add_long_memory("P1", "SV001", "Player likes music.", "friendly")
    records = store.list_long_memories("P1", "SV001")

    assert records[0]["memory_id"] == memory_id
    assert records[0]["text"] == "Player likes music."


def test_long_memories_are_listed_newest_first_for_rapid_inserts(tmp_path: Path):
    store = MemoryStore(tmp_path / "town.db", short_limit=10)

    first_id = store.add_long_memory("P1", "SV001", "First memory.", "neutral")
    second_id = store.add_long_memory("P1", "SV001", "Second memory.", "friendly")
    third_id = store.add_long_memory("P1", "SV001", "Third memory.", "happy")

    records = store.list_long_memories("P1", "SV001")

    assert [record["memory_id"] for record in records] == [
        third_id,
        second_id,
        first_id,
    ]
