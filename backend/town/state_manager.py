from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from backend.models import NPCStatus


class TownStateManager:
    def __init__(self, registry: Any, batch_generator: Any):
        self.registry = registry
        self.batch_generator = batch_generator
        self._statuses: list[NPCStatus] = []

    def refresh(self) -> list[NPCStatus]:
        generated = self.batch_generator.generate(self.registry.list_npcs())
        now = datetime.now(UTC)
        self._statuses = [NPCStatus(updated_at=now, **item) for item in generated]
        return self._statuses

    def get_statuses(self) -> list[NPCStatus]:
        if not self._statuses:
            return self.refresh()
        return self._statuses
