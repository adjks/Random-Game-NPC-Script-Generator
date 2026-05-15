from pathlib import Path
import sys

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.main import create_app


class FakeService:
    def health(self):
        return {"status": "ok"}

    def list_npcs(self):
        return []

    def get_npc(self, npc_id):
        return {"npc_id": npc_id, "name": "Nova"}

    def get_statuses(self):
        return [{"npc_id": "SV001", "name": "Shane", "status": "working"}]

    def get_memories(self, player_id, npc_id):
        return [{"memory_id": "m1", "player_id": player_id, "npc_id": npc_id}]

    def get_relationship(self, player_id, npc_id):
        return {
            "score": 1,
            "level": "acquaintance",
            "last_delta": 1,
            "reason": "normal",
        }

    def chat(self, request):
        return {
            "npc_id": request.npc_id,
            "player_id": request.player_id,
            "reply": "hello",
            "emotion": "neutral",
            "slot": "small_talk",
            "relationship": {
                "score": 1,
                "level": "acquaintance",
                "last_delta": 1,
                "reason": "normal",
            },
            "evidence": {"lore": [], "short_memory": [], "long_memory": []},
            "audit": {},
        }


def test_health_route():
    client = TestClient(create_app(FakeService()))

    assert client.get("/health").json() == {"status": "ok"}


def test_chat_route():
    client = TestClient(create_app(FakeService()))

    response = client.post(
        "/chat", json={"npc_id": "SV001", "player_id": "P1", "message": "hello"}
    )

    assert response.status_code == 200
    assert response.json()["reply"] == "hello"


def test_status_route_is_not_shadowed_by_npc_id_route():
    client = TestClient(create_app(FakeService()))

    response = client.get("/npcs/status")

    assert response.status_code == 200
    assert response.json()[0]["status"] == "working"


def test_relationship_and_memory_routes():
    client = TestClient(create_app(FakeService()))

    memories = client.get("/npcs/SV001/memories?player_id=P1")
    relationship = client.get("/npcs/SV001/relationship?player_id=P1")

    assert memories.json()[0]["player_id"] == "P1"
    assert relationship.json()["level"] == "acquaintance"
