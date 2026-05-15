from __future__ import annotations

from typing import Any


class RelationshipManager:
    def __init__(self, memory_store: Any):
        self.memory_store = memory_store

    def get(self, player_id: str, npc_id: str) -> dict[str, Any]:
        return self.memory_store.get_relationship(player_id, npc_id)

    def update(
        self,
        player_id: str,
        npc_id: str,
        message: str | None,
        emotion: str | None,
        denied: bool,
    ) -> dict[str, Any]:
        current = self.get(player_id, npc_id)
        delta = self._delta(message, emotion, denied)
        score = max(-20, min(100, int(current["score"]) + delta))
        level = self._level(score)
        reason = self._reason(delta, denied)

        self.memory_store.save_relationship(
            player_id=player_id,
            npc_id=npc_id,
            score=score,
            level=level,
            last_delta=delta,
            reason=reason,
        )
        return self.get(player_id, npc_id)

    def _delta(
        self, message: str | None, emotion: str | None, denied: bool
    ) -> int:
        if denied:
            return -1

        normalized_message = (message or "").lower()
        normalized_emotion = (emotion or "").strip().lower()
        if "thanks" in normalized_message or normalized_emotion in {
            "friendly",
            "cheerful",
        }:
            return 2
        return 1

    def _level(self, score: int) -> str:
        if score >= 60:
            return "trusted"
        if score >= 20:
            return "friendly"
        if score >= 1:
            return "acquaintance"
        return "stranger"

    def _reason(self, delta: int, denied: bool) -> str:
        if denied:
            return "guardrail refusal"
        if delta >= 2:
            return "friendly interaction"
        return "normal interaction"
