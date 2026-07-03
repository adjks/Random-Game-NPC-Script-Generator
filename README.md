# Cyber Town NPC Agent System

A playable, memory-augmented AI town that turns static NPC dialogue generation into a small Godot-powered cyber town.
The project combines a Godot 2D frontend, a FastAPI backend, LangChain-based NPC agents, SQLite persistence, and Qdrant vector retrieval so that each NPC can remember player interactions, maintain emotional state, and respond through a controllable API.

---

## Project Overview

This repository currently implements the first playable version of the Cyber Town system. Each NPC:

- Has a lightweight persona and world profile defined in backend data.
- Is represented in the backend as an independent `SimpleAgent`-style runtime.
- Grounds replies in NPC profile, town state, relationship state, short-term memory, and long-term memory.
- Uses slot-based routing, safety filters, retrieval, and an emotion engine before generation.
- Stores short-term interaction history and long-term memories.
- Updates relationship score and relationship level after chat turns.
- Can be reached from a Godot 4.6 frontend through stable FastAPI endpoints.

The original NPC script generator has been refactored into a game-ready architecture:

- `backend/` contains all Python backend, agent, memory, and API code.
- `frontend/godot/` contains the Godot client, scenes, scripts, and pixel assets.
- `project/` keeps the original implementation context for reference.

---

## Technology Stack

### Frontend

- **Godot 4.6.x**: game engine and editor.
- **GDScript**: frontend gameplay, UI, and API client logic.
- **2D Node System**: `Node2D`, `CharacterBody2D`, `Area2D`, `Camera2D`, `CanvasLayer`.
- **TileMapLayer / Sprite2D**: pixel-style town rendering and character display.
- **HTTPRequest**: direct communication with the FastAPI backend.
- **Godot scenes**: `.tscn` files for `Main`, `CyberTown`, `Player`, `NPC`, `DialoguePanel`, and `InteractionHint`.
- **Pixel assets**: office/town background and character sprites adapted from the reference Godot project assets.

### Backend API

- **Python 3.10+**: backend runtime.
- **FastAPI**: HTTP API layer.
- **Uvicorn**: local ASGI server.
- **Pydantic v2**: request and response data validation.
- **python-dotenv**: local environment variable loading.
- **pytest**: automated backend and frontend structure tests.

### Agent Layer

- **LangChain**: agent orchestration and LLM invocation.
- **langchain-openai**: OpenAI-compatible chat model adapter.
- **OpenAI-compatible LLM APIs**: supports providers such as OpenAI-compatible DeepSeek endpoints when configured through environment variables.
- **Custom NPC runtime**: central `backend/agents.py` runtime for NPC reply generation.
- **Emotion engine**: deterministic emotion selection and style control.
- **Relationship manager**: player-NPC affinity score and level updates.

### Memory And Retrieval

- **SQLite**: first-version persistent relational storage for memories and relationship data.
- **Qdrant client**: vector storage and retrieval interface.
- **Short-term memory**: recent turn history.
- **Long-term memory**: persisted memory records.
- **Runtime retriever**: retrieves both short-term and long-term memory for each chat turn.

### Data And Runtime

- **JSON backend data**: NPC profiles, lore, slot rules, and town seed data.
- **Local storage directory**: runtime data is written under `backend/storage/`.
- **HTTP JSON API**: Godot talks to the backend through `/health`, `/npcs`, `/npcs/status`, `/chat`, and relationship endpoints.

---

## Written Report

A detailed written report explaining the original system design, methodology, and implementation decisions is available here:

[Written Report (PDF)](https://github.com/Speechless666/Random-Game-NPC-Script-Generator/blob/main/Report.pdf)

---

# Getting Started

## 1. Clone Repository

```bash
git clone https://github.com/Speechless666/Random-Game-NPC-Script-Generator
cd Random-Game-NPC-Script-Generator
```

If you are working in the generated Cyber Town worktree, use:

```powershell
cd D:\NUS_AI4S\DSA4213\code\FinalReport\adjks\worktrees\cyber-town-backend
```

## 2. Create Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate           # Windows
source venv/bin/activate        # macOS/Linux
```

## 3. Install Backend Dependencies

```bash
pip install -r backend/requirements.txt
```

The backend dependencies include:

- `fastapi`
- `uvicorn[standard]`
- `pydantic>=2`
- `python-dotenv`
- `langchain`
- `langchain-openai`
- `qdrant-client`
- `pytest`

## 4. Configure LLM Settings

Create or update `backend/.env`.

Typical variables:

```env
LLM_API_KEY=your_api_key_here
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL_ID=gpt-4o-mini
```

For OpenAI-compatible providers, set `LLM_BASE_URL` to the provider's OpenAI-compatible endpoint. For example, DeepSeek-style endpoints are normalized by the backend when the base host is configured without `/v1`.

Do not commit real API keys.

## 5. Start The FastAPI Backend

Run this command from the repository root, not from inside `backend/`:

```powershell
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

Useful local endpoints:

- `GET http://127.0.0.1:8000/health`
- `GET http://127.0.0.1:8000/npcs`
- `GET http://127.0.0.1:8000/npcs/status`
- `GET http://127.0.0.1:8000/npcs/{npc_id}/relationship?player_id=player_001`
- `POST http://127.0.0.1:8000/chat`

Swagger UI is available at:

```text
http://127.0.0.1:8000/docs
```

## 6. Run The Godot Frontend

Open the Godot project:

```text
frontend/godot/project.godot
```

Recommended editor/runtime:

```text
Godot 4.6.x
```

On this machine, the tested executable is:

```text
D:\tools\Godot_v4.6.3-stable_win64.exe
```

The Godot frontend defaults to:

```text
http://127.0.0.1:8000
```

This value is centralized in:

```text
frontend/godot/scripts/config/api_config.gd
```

---

# Demo

Current first-version demo flow:

1. Start the FastAPI backend.
2. Open `frontend/godot/project.godot` in Godot 4.6.
3. Run the project.
4. Move the player in the pixel office/town scene.
5. Walk near an NPC.
6. Press `E` to open the dialogue panel.
7. Type a message and send it to `/chat`.
8. The UI displays the NPC reply, emotion, and relationship state.

The frontend also handles backend and LLM connection failures with readable messages instead of crashing.

---

# Core Components

## 1. FastAPI App (`backend/main.py`)

- Creates the `Cyber Town Backend` app.
- Exposes health, NPC, status, memory, relationship, and chat routes.
- Converts LLM configuration and connection failures into frontend-safe JSON errors.

## 2. Service Layer (`backend/core/service.py`)

- Owns the high-level NPC service interface.
- Loads settings, registry data, memory stores, state managers, and chat pipeline.
- Provides API-ready methods consumed by FastAPI routes.

## 3. Chat Pipeline (`backend/core/pipeline.py`)

- Routes each player message.
- Runs safety and retrieval.
- Builds agent context.
- Calls the NPC agent runtime.
- Updates memory, emotion, relationship, and logs.

## 4. Agent Runtime (`backend/agents.py`)

- Provides the unified LangChain-based NPC generation layer.
- Uses OpenAI-compatible chat models through `langchain-openai`.
- Normalizes compatible provider base URLs where needed.

## 5. Runtime Modules (`backend/runtime/`)

- `router.py`: slot-style message routing.
- `filters.py`: guardrail and tag checks.
- `retriever.py`: retrieves public context, short-term memory, and long-term memory.
- `emotion_engine.py`: emotion selection.
- `safety.py`: response safety utilities.
- `json_utils.py`: structured parsing helpers.

## 6. Memory System (`backend/memory/`)

- `store.py`: SQLite-backed memory and relationship persistence.
- `vector_store.py`: Qdrant vector-store integration.
- `schema.py`: memory data structures.

Memory is split into:

- **Short-term memory:** recent conversation turns.
- **Long-term memory:** persisted memories with vector retrieval support.

## 7. Town State (`backend/town/`)

- `state_manager.py`: NPC status and town state.
- `relationship_manager.py`: player-NPC affinity and relationship labels.
- `batch_generator.py`: utilities for batch NPC/state generation.

## 8. Godot Frontend (`frontend/godot/`)

- `project.godot`: Godot project, main scene, input map, pixel rendering settings.
- `scenes/main/Main.tscn`: game entry scene.
- `scenes/world/CyberTown.tscn`: playable town/office scene.
- `scenes/actors/Player.tscn`: controllable player.
- `scenes/actors/NPC.tscn`: NPC display and interaction body.
- `scenes/ui/DialoguePanel.tscn`: chat UI.
- `scenes/ui/InteractionHint.tscn`: nearby NPC prompt.
- `scripts/api/api_client.gd`: only frontend HTTP client.
- `scripts/config/api_config.gd`: backend URL and frontend API constants.

---

# Testing

Run backend tests:

```powershell
pytest -v
```

Run Godot frontend structure tests:

```powershell
pytest tests\test_godot_frontend.py -v
```

Run a Godot headless load check:

```powershell
D:\tools\Godot_v4.6.3-stable_win64.exe --headless --path frontend\godot --quit
```

The full manual acceptance test is:

- Backend `/health` returns ok.
- `/npcs` returns NPC profiles.
- `/npcs/status` returns NPC status records.
- Godot project opens without missing script errors.
- Player moves in the scene.
- NPCs display with pixel character sprites.
- Interaction hint appears near an NPC.
- Pressing `E` opens the dialogue panel.
- `/chat` success displays reply, emotion, and relationship.
- `/chat` failure displays a readable error.

---

# Evaluation Summary

The current first-version Cyber Town backend and frontend focus on:

- Stable API-first NPC interaction.
- Clear separation between Godot rendering and Python agent logic.
- Memory-aware NPC replies.
- Relationship and emotion updates.
- Frontend-safe backend error handling.
- A replaceable pixel-art Godot scene.

---

# Future Work

- NPC-to-NPC conversation and multi-agent simulation.
- NPC schedules, movement, and pathfinding.
- Richer Godot interaction UI.
- Quest and task systems.
- More precise memory summarization and forgetting.
- Production Qdrant deployment instead of local first-version storage.
- More complete sprite animation and scene art replacement.

---

# License

TODO

# Acknowledgements

The original NPC dialogue engine design comes from the Random Game NPC Script Generator project.
The current Godot frontend references the project structure and pixel-art asset approach from `Helloagents-AI-Town`.
