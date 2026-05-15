from __future__ import annotations

from typing import Any


class BatchStatusGenerator:
    def __init__(self, agent_runtime: Any):
        self.agent_runtime = agent_runtime

    def generate(self, npcs: list[Any]) -> list[dict[str, str]]:
        return [
            {
                "npc_id": npc.npc_id,
                "name": npc.name,
                "status": f"{npc.name} is going about the day.",
                "emotion": npc.baseline_emotion,
            }
            for npc in npcs
        ]
