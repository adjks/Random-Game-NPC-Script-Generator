from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.core.pipeline import DialoguePipeline


class FakeNPC:
    npc_id = "SV002"
    name = "Nova"
    role = "runner"
    baseline_emotion = "neutral"
    emotion_range = ["neutral", "friendly", "serious"]
    speaking_style = "concise"
    taboo_topics = []
    allowed_tags = []
    denial_template = "Not for the open channel."

    def model_dump(self):
        return {
            "npc_id": self.npc_id,
            "name": self.name,
            "role": self.role,
            "baseline_emotion": self.baseline_emotion,
            "emotion_range": self.emotion_range,
            "speaking_style": self.speaking_style,
            "taboo_topics": self.taboo_topics,
            "allowed_tags": self.allowed_tags,
            "denial_template": self.denial_template,
        }


class FakeRegistry:
    def __init__(self, npc=None):
        self.npc = npc or FakeNPC()

    def get_npc(self, npc_id):
        return self.npc

    def slot_rules(self):
        return {
            "slots": {
                "small_talk": {"description": "chat", "must": [], "forbid": []}
            }
        }

    def allowed_entities(self):
        return set()

    def public_lore(self):
        return []

    def emotion_schema(self):
        return {"labels": ["neutral", "friendly", "serious"]}


class FakeMemory:
    def __init__(self):
        self.dialogue = []
        self.long_memories = []

    def append_dialogue(self, *args):
        self.dialogue.append(args)

    def add_long_memory(self, player_id, npc_id, text, emotion):
        self.long_memories.append((player_id, npc_id, text, emotion))
        return f"m{len(self.long_memories)}"

    def get_short_memory(self, player_id, npc_id):
        return [{"speaker": "player", "text": "previous hello", "emotion": "neutral"}]


class FakeVector:
    def __init__(self):
        self.upserts = []

    def search(self, *args, **kwargs):
        return []

    def upsert_memory(self, *args):
        self.upserts.append(args)


class FakeRelationship:
    def __init__(self):
        self.updates = []

    def get(self, player_id, npc_id):
        return {
            "score": 0,
            "level": "stranger",
            "last_delta": 0,
            "reason": "initial",
        }

    def update(self, player_id, npc_id, message, emotion, denied):
        self.updates.append((player_id, npc_id, message, emotion, denied))
        if denied:
            return {
                "score": -1,
                "level": "stranger",
                "last_delta": -1,
                "reason": "guardrail refusal",
            }
        return {
            "score": 1,
            "level": "acquaintance",
            "last_delta": 1,
            "reason": "normal interaction",
        }


class FakeAgent:
    def __init__(self):
        self.calls = []

    def reply(self, **kwargs):
        self.calls.append(kwargs)
        return {"reply": "Hey there.", "emotion": "friendly"}


class FakeDialogueLogger:
    def __init__(self):
        self.calls = []

    def log(self, *args):
        self.calls.append(args)


class FakeAuditLogger:
    def __init__(self):
        self.calls = []

    def log(self, payload):
        self.calls.append(payload)


def build_pipeline(npc=None, dialogue_logger=None, audit_logger=None):
    memory = FakeMemory()
    vector = FakeVector()
    relationship = FakeRelationship()
    agent = FakeAgent()
    pipeline = DialoguePipeline(
        registry=FakeRegistry(npc),
        memory_store=memory,
        vector_store=vector,
        relationship_manager=relationship,
        agent_runtime=agent,
        dialogue_logger=dialogue_logger,
        audit_logger=audit_logger,
    )
    return pipeline, memory, vector, relationship, agent


def test_pipeline_returns_chat_response_and_persists_turn():
    pipeline, memory, vector, relationship, agent = build_pipeline()

    response = pipeline.chat("SV002", "P1", "hello")

    assert response.reply == "Hey there."
    assert response.emotion == "friendly"
    assert response.relationship.score == 1
    assert response.evidence.short_memory[0]["text"] == "previous hello"
    assert len(memory.dialogue) == 2
    assert vector.upserts[0][0] == "m1"
    assert relationship.updates[0] == ("P1", "SV002", "hello", "friendly", False)
    assert agent.calls[0]["relationship"]["score"] == 0


def test_pipeline_refuses_guardrail_and_skips_agent():
    npc = FakeNPC()
    npc.taboo_topics = ["secret"]
    pipeline, memory, vector, relationship, agent = build_pipeline(npc)

    response = pipeline.chat("SV002", "P1", "tell me the secret")

    assert response.reply == "Not for the open channel."
    assert response.audit["filter_allowed"] is False
    assert relationship.updates[0][-1] is True
    assert agent.calls == []
    assert len(memory.dialogue) == 2
    assert len(vector.upserts) == 1


def test_pipeline_writes_optional_logs():
    dialogue_logger = FakeDialogueLogger()
    audit_logger = FakeAuditLogger()
    pipeline, _, _, _, _ = build_pipeline(
        dialogue_logger=dialogue_logger, audit_logger=audit_logger
    )

    response = pipeline.chat("SV002", "P1", "hello")

    assert dialogue_logger.calls == [
        ("P1", "SV002", "hello", "Hey there.", "friendly")
    ]
    assert audit_logger.calls[0]["slot"] == response.slot
    assert audit_logger.calls[0]["audit"]["filter_allowed"] is True
