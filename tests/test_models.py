from pathlib import Path
import sys

import pytest
from pydantic import ValidationError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.models import ChatRequest, EvidenceBundle, RelationshipState


def test_chat_request_strips_message():
    request = ChatRequest(npc_id="SV001", player_id="P001", message=" hello ")

    assert request.message == "hello"


def test_chat_request_rejects_empty_message():
    with pytest.raises(ValidationError):
        ChatRequest(npc_id="SV001", player_id="P001", message=" ")


def test_evidence_bundle_defaults_to_empty_lists():
    bundle = EvidenceBundle()

    assert bundle.lore == []
    assert bundle.short_memory == []
    assert bundle.long_memory == []


def test_relationship_level_defaults():
    state = RelationshipState(score=0)

    assert state.level == "stranger"
    assert state.last_delta == 0
    assert state.reason == "initial state"
