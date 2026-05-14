from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator


class NPCProfile(BaseModel):
    npc_id: str
    name: str
    role: str
    baseline_emotion: str = "neutral"
    emotion_range: list[str] = Field(default_factory=list)
    style_emotion_map: dict[str, Any] = Field(default_factory=dict)
    speaking_style: str = ""
    taboo_topics: list[str] = Field(default_factory=list)
    allowed_tags: list[str] = Field(default_factory=list)
    denial_template: str = "I cannot discuss that topic."


class ChatRequest(BaseModel):
    npc_id: str
    player_id: str = "player_001"
    message: str

    @field_validator("message")
    @classmethod
    def strip_and_require_message(cls, value: str) -> str:
        message = value.strip()
        if not message:
            raise ValueError("message must not be empty")
        return message


class MemoryRecord(BaseModel):
    memory_id: str
    player_id: str
    npc_id: str
    text: str
    source: str
    emotion: str = "neutral"
    created_at: datetime


class EvidenceBundle(BaseModel):
    lore: list[dict[str, Any]] = Field(default_factory=list)
    short_memory: list[dict[str, Any]] = Field(default_factory=list)
    long_memory: list[dict[str, Any]] = Field(default_factory=list)


class RelationshipState(BaseModel):
    score: int
    level: str = "stranger"
    last_delta: int = 0
    reason: str = "initial state"


class ChatResponse(BaseModel):
    npc_id: str
    player_id: str
    reply: str
    emotion: str
    slot: str
    relationship: RelationshipState
    evidence: EvidenceBundle
    audit: dict[str, Any] = Field(default_factory=dict)


class NPCStatus(BaseModel):
    npc_id: str
    name: str
    status: str
    emotion: str = "neutral"
    updated_at: datetime
