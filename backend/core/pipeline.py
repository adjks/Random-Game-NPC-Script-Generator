from __future__ import annotations

from typing import Any

from backend.models import ChatResponse, EvidenceBundle, RelationshipState
from backend.runtime.emotion_engine import post_infer, pre_hint
from backend.runtime.filters import precheck_guardrails
from backend.runtime.retriever import retrieve_evidence
from backend.runtime.router import route_message
from backend.runtime.safety import build_refusal


class DialoguePipeline:
    def __init__(
        self,
        registry: Any,
        memory_store: Any,
        vector_store: Any,
        relationship_manager: Any,
        agent_runtime: Any,
        dialogue_logger: Any | None = None,
        audit_logger: Any | None = None,
    ):
        self.registry = registry
        self.memory_store = memory_store
        self.vector_store = vector_store
        self.relationship_manager = relationship_manager
        self.agent_runtime = agent_runtime
        self.dialogue_logger = dialogue_logger
        self.audit_logger = audit_logger

    def chat(self, npc_id: str, player_id: str, message: str) -> ChatResponse:
        npc_model = self.registry.get_npc(npc_id)
        npc = npc_model.model_dump()
        route = route_message(message, _registry_value(self.registry, "slot_rules"))
        guard = precheck_guardrails(
            message, npc, set(_registry_value(self.registry, "allowed_entities"))
        )

        evidence_result = {
            "flags": {"insufficient": False},
            "evidence": {"lore": [], "short_memory": [], "long_memory": []},
            "audit": {},
        }
        denied = not guard["allow"]

        if denied:
            reply = build_refusal(guard)
            emotion = "serious"
        else:
            evidence_result = retrieve_evidence(
                message=message,
                player_id=player_id,
                npc_id=npc_id,
                public_lore=_registry_value(self.registry, "public_lore"),
                route=route,
                memory_store=self.memory_store,
                vector_store=self.vector_store,
            )
            hint = pre_hint(
                message=message,
                npc=npc,
                route=route,
                last_emotion=None,
                emotion_schema=_registry_value(self.registry, "emotion_schema"),
            )
            if evidence_result["flags"]["insufficient"]:
                reply = (
                    "I only know what is openly shared around town, "
                    "and I do not have enough to answer that."
                )
                emotion = "neutral"
            else:
                relationship = self.relationship_manager.get(player_id, npc_id)
                generated = self.agent_runtime.reply(
                    npc=npc,
                    message=message,
                    route=route,
                    evidence=evidence_result["evidence"],
                    emotion_hint=hint,
                    relationship=relationship,
                )
                reply = generated["reply"]
                emotion = post_infer(reply, generated["emotion"], npc)["emotion"]

        self.memory_store.append_dialogue(
            player_id, npc_id, "player", message, "neutral", route["slot"]
        )
        self.memory_store.append_dialogue(
            player_id, npc_id, "npc", reply, emotion, route["slot"]
        )
        memory_text = f"Player said: {message} NPC replied: {reply}"
        memory_id = self.memory_store.add_long_memory(
            player_id, npc_id, memory_text, emotion
        )
        self.vector_store.upsert_memory(memory_id, player_id, npc_id, memory_text)
        relationship_state = self.relationship_manager.update(
            player_id, npc_id, message, emotion, denied
        )

        response = ChatResponse(
            npc_id=npc_id,
            player_id=player_id,
            reply=reply,
            emotion=emotion,
            slot=route["slot"],
            relationship=RelationshipState(**relationship_state),
            evidence=EvidenceBundle(**evidence_result["evidence"]),
            audit={
                "filter_allowed": guard["allow"],
                "filter_reason": guard["reason"],
                "retrieval_insufficient": evidence_result["flags"]["insufficient"],
                "retrieval": evidence_result["audit"],
            },
        )
        if self.dialogue_logger:
            self.dialogue_logger.log(player_id, npc_id, message, reply, emotion)
        if self.audit_logger:
            self.audit_logger.log(
                {
                    "player_id": player_id,
                    "npc_id": npc_id,
                    "slot": route["slot"],
                    "emotion": emotion,
                    "audit": response.audit,
                }
            )
        return response


def _registry_value(registry: Any, name: str) -> Any:
    value = getattr(registry, name)
    if callable(value):
        return value()
    return value
