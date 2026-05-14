import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.core.errors import RegistryDataError, UnknownNPCError
from backend.core.registry import NPCRegistry


def write_data(path: Path):
    path.write_text(
        json.dumps(
            {
                "npc": [
                    {
                        "npc_id": "SV001",
                        "name": "Shane",
                        "role": "farmhand",
                        "baseline_emotion": "serious",
                        "emotion_range": "neutral, serious",
                        "style_emotion_map": "serious: Curt replies",
                        "speaking_style": "Blunt",
                        "taboo_topics": "drinking habits, personal trauma",
                        "allowed_tags": "farm, work",
                        "denial_template": "I'd rather not talk about that.",
                    }
                ],
                "allowed_entities": ["farm"],
                "lore_public": [
                    {
                        "fact_id": "L1",
                        "entity": "farm",
                        "fact": "The farm is public.",
                        "tags": "farm",
                    }
                ],
                "slot_rules": {"slots": {"small_talk": {"description": "chat", "must": [], "forbid": []}}},
                "emotion_schema_runtime": {"labels": ["neutral", "serious"]},
            }
        ),
        encoding="utf-8",
    )


def test_registry_loads_npc_lists(tmp_path: Path):
    data_path = tmp_path / "data.json"
    write_data(data_path)

    registry = NPCRegistry.from_file(data_path)

    npc = registry.get_npc("SV001")
    assert npc.name == "Shane"
    assert npc.emotion_range == ["neutral", "serious"]
    assert npc.taboo_topics == ["drinking habits", "personal trauma"]


def test_registry_raises_for_unknown_npc(tmp_path: Path):
    data_path = tmp_path / "data.json"
    write_data(data_path)
    registry = NPCRegistry.from_file(data_path)

    with pytest.raises(UnknownNPCError):
        registry.get_npc("missing")


def test_registry_raises_for_missing_top_level_key(tmp_path: Path):
    data_path = tmp_path / "data.json"
    write_data(data_path)
    data = json.loads(data_path.read_text(encoding="utf-8"))
    del data["slot_rules"]
    data_path.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(RegistryDataError, match="slot_rules"):
        NPCRegistry.from_file(data_path)


def test_registry_raises_for_malformed_style_map_token(tmp_path: Path):
    data_path = tmp_path / "data.json"
    write_data(data_path)
    data = json.loads(data_path.read_text(encoding="utf-8"))
    data["npc"][0]["style_emotion_map"] = "serious: Curt replies; malformed token"
    data_path.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(RegistryDataError, match="SV001.*malformed token"):
        NPCRegistry.from_file(data_path)


def test_registry_loads_real_backend_data():
    data_path = Path(__file__).resolve().parents[1] / "backend" / "data.json"

    registry = NPCRegistry.from_file(data_path)

    assert len(registry.list_npcs()) == 3
    assert registry.allowed_entities
    assert registry.public_lore
    assert registry.emotion_schema["labels"]
