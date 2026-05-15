from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.town.batch_generator import BatchStatusGenerator
from backend.town.state_manager import TownStateManager


class FakeRegistry:
    def list_npcs(self):
        class NPC:
            npc_id = "SV001"
            name = "Shane"
            baseline_emotion = "serious"

        return [NPC()]


class FakeBatchGenerator:
    def __init__(self):
        self.calls = 0

    def generate(self, npcs):
        self.calls += 1
        return [
            {
                "npc_id": "SV001",
                "name": "Shane",
                "status": "Checking the town board.",
                "emotion": "serious",
            }
        ]


def test_state_manager_refreshes_statuses():
    manager = TownStateManager(FakeRegistry(), FakeBatchGenerator())

    statuses = manager.refresh()

    assert statuses[0].status == "Checking the town board."
    assert statuses[0].emotion == "serious"


def test_state_manager_uses_cached_statuses_until_refresh():
    batch = FakeBatchGenerator()
    manager = TownStateManager(FakeRegistry(), batch)

    first = manager.get_statuses()
    second = manager.get_statuses()

    assert first is second
    assert batch.calls == 1


def test_batch_status_generator_uses_npc_defaults():
    generator = BatchStatusGenerator(agent_runtime=None)

    statuses = generator.generate(FakeRegistry().list_npcs())

    assert statuses == [
        {
            "npc_id": "SV001",
            "name": "Shane",
            "status": "Shane is going about the day.",
            "emotion": "serious",
        }
    ]
