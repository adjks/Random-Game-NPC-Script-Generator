from __future__ import annotations

from fastapi import FastAPI

from backend.config import Settings
from backend.core.service import NPCService
from backend.models import ChatRequest


def create_app(service=None) -> FastAPI:
    app = FastAPI(title="Cyber Town Backend")
    app.state.service = service
    app.state.settings = Settings()

    def current_service():
        if app.state.service is None:
            app.state.service = NPCService(app.state.settings)
        return app.state.service

    @app.get("/health")
    def health():
        if app.state.service is None:
            return {"status": "ok"}
        return current_service().health()

    @app.get("/npcs")
    def list_npcs():
        return current_service().list_npcs()

    @app.get("/npcs/status")
    def get_statuses():
        return current_service().get_statuses()

    @app.get("/npcs/{npc_id}")
    def get_npc(npc_id: str):
        return current_service().get_npc(npc_id)

    @app.get("/npcs/{npc_id}/memories")
    def get_memories(npc_id: str, player_id: str = "player_001"):
        return current_service().get_memories(player_id, npc_id)

    @app.get("/npcs/{npc_id}/relationship")
    def get_relationship(npc_id: str, player_id: str = "player_001"):
        return current_service().get_relationship(player_id, npc_id)

    @app.post("/chat")
    def chat(request: ChatRequest):
        return current_service().chat(request)

    return app


app = create_app()
