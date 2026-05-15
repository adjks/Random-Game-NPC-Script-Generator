from __future__ import annotations

from datetime import date
from pathlib import Path


class DialogueLogger:
    def __init__(self, logs_dir: Path):
        self.logs_dir = Path(logs_dir)
        self.logs_dir.mkdir(parents=True, exist_ok=True)

    def log(
        self,
        player_id: str,
        npc_id: str,
        message: str,
        reply: str,
        emotion: str,
    ) -> None:
        path = self.logs_dir / f"dialogue_{date.today().isoformat()}.log"
        with path.open("a", encoding="utf-8") as handle:
            handle.write(f"{player_id} -> {npc_id}: {message}\n")
            handle.write(f"{npc_id} -> {player_id}: {reply} ({emotion})\n")
