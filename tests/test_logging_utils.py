import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.logging_utils.audit_logger import AuditLogger
from backend.logging_utils.dialogue_logger import DialogueLogger


def test_dialogue_logger_writes_human_readable_line(tmp_path: Path):
    logger = DialogueLogger(tmp_path)

    logger.log("P1", "SV001", "hello", "hi", "friendly")

    files = list(tmp_path.glob("dialogue_*.log"))
    text = files[0].read_text(encoding="utf-8")
    assert "P1 -> SV001: hello" in text
    assert "SV001 -> P1: hi (friendly)" in text


def test_audit_logger_writes_jsonl(tmp_path: Path):
    logger = AuditLogger(tmp_path)

    logger.log({"npc_id": "SV001", "slot": "small_talk"})

    files = list(tmp_path.glob("audit_*.jsonl"))
    assert json.loads(files[0].read_text(encoding="utf-8").strip())[
        "slot"
    ] == "small_talk"
