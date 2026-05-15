from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any


class AuditLogger:
    def __init__(self, logs_dir: Path):
        self.logs_dir = Path(logs_dir)
        self.logs_dir.mkdir(parents=True, exist_ok=True)

    def log(self, payload: dict[str, Any]) -> None:
        path = self.logs_dir / f"audit_{date.today().isoformat()}.jsonl"
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload, ensure_ascii=False) + "\n")
