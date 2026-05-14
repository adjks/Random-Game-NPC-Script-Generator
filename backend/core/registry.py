from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from backend.core.errors import RegistryDataError, UnknownNPCError
from backend.models import NPCProfile


_REQUIRED_TOP_LEVEL_KEYS: dict[str, type] = {
    "npc": list,
    "allowed_entities": list,
    "lore_public": list,
    "slot_rules": dict,
    "emotion_schema_runtime": dict,
}


def _split_csv(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]

    text = str(value).replace(";", ",")
    return [item.strip() for item in text.split(",") if item.strip()]


def _parse_style_map(value: Any, npc_id: str) -> dict[str, str]:
    if value is None:
        return {}
    if isinstance(value, dict):
        return {str(key).strip(): str(item).strip() for key, item in value.items() if str(key).strip()}

    text = str(value)
    separator = ";" if ";" in text else ","
    style_map: dict[str, str] = {}
    for item in text.split(separator):
        token = item.strip()
        if not token:
            continue
        if ":" not in token:
            raise RegistryDataError(f"NPC '{npc_id}' has malformed style_emotion_map token: {token!r}")
        emotion, style = token.split(":", 1)
        emotion = emotion.strip()
        if emotion:
            style_map[emotion] = style.strip()
    return style_map


class NPCRegistry:
    def __init__(
        self,
        npcs: list[NPCProfile],
        allowed_entities: list[str],
        public_lore: list[dict[str, Any]],
        slot_rules: dict[str, Any],
        emotion_schema: dict[str, Any],
    ) -> None:
        self._npcs = {npc.npc_id: npc for npc in npcs}
        self._allowed_entities = allowed_entities
        self._public_lore = public_lore
        self._slot_rules = slot_rules
        self._emotion_schema = emotion_schema

    @classmethod
    def from_file(cls, path: Path) -> NPCRegistry:
        data = json.loads(path.read_text(encoding="utf-8"))
        _validate_registry_data(data, path)
        npcs = [NPCProfile(**_normalize_npc(raw_npc)) for raw_npc in data["npc"]]

        return cls(
            npcs=npcs,
            allowed_entities=data["allowed_entities"],
            public_lore=data["lore_public"],
            slot_rules=data["slot_rules"],
            emotion_schema=data["emotion_schema_runtime"],
        )

    def list_npcs(self) -> list[NPCProfile]:
        return list(self._npcs.values())

    def get_npc(self, npc_id: str) -> NPCProfile:
        try:
            return self._npcs[npc_id]
        except KeyError as exc:
            raise UnknownNPCError(f"Unknown NPC id: {npc_id}") from exc

    @property
    def allowed_entities(self) -> list[str]:
        return self._allowed_entities

    @property
    def public_lore(self) -> list[dict[str, Any]]:
        return self._public_lore

    @property
    def slot_rules(self) -> dict[str, Any]:
        return self._slot_rules

    @property
    def emotion_schema(self) -> dict[str, Any]:
        return self._emotion_schema


def _normalize_npc(raw_npc: dict[str, Any]) -> dict[str, Any]:
    npc = dict(raw_npc)
    npc_id = str(npc.get("npc_id", "<unknown>"))
    npc["emotion_range"] = _split_csv(npc.get("emotion_range"))
    npc["taboo_topics"] = _split_csv(npc.get("taboo_topics"))
    npc["allowed_tags"] = _split_csv(npc.get("allowed_tags"))
    npc["style_emotion_map"] = _parse_style_map(npc.get("style_emotion_map"), npc_id)
    return npc


def _validate_registry_data(data: Any, path: Path) -> None:
    if not isinstance(data, dict):
        raise RegistryDataError(f"{path}: top-level registry data must be an object")

    for key, expected_type in _REQUIRED_TOP_LEVEL_KEYS.items():
        if key not in data:
            raise RegistryDataError(f"{path}: missing required key '{key}'")
        if not isinstance(data[key], expected_type):
            expected_name = expected_type.__name__
            actual_name = type(data[key]).__name__
            raise RegistryDataError(
                f"{path}: key '{key}' must be {expected_name}, got {actual_name}"
            )
