from pathlib import Path
import re


GODOT_ROOT = Path(__file__).resolve().parents[1] / "frontend" / "godot"


def test_godot_frontend_required_files_exist():
    required = [
        "project.godot",
        "scenes/main/Main.tscn",
        "scenes/world/CyberTown.tscn",
        "scenes/actors/Player.tscn",
        "scenes/actors/NPC.tscn",
        "scenes/ui/DialoguePanel.tscn",
        "scenes/ui/InteractionHint.tscn",
        "scripts/api/api_client.gd",
        "scripts/config/api_config.gd",
        "assets/tiles/cyber_town_tileset.png",
        "assets/sprites/player.png",
        "assets/sprites/npc_placeholder.png",
    ]

    missing = [path for path in required if not (GODOT_ROOT / path).exists()]

    assert missing == []


def test_godot_scene_resource_paths_exist():
    references = []
    for scene_path in GODOT_ROOT.rglob("*.tscn"):
        text = scene_path.read_text(encoding="utf-8")
        references.extend(re.findall(r'path="res://([^"]+)"', text))

    missing = [path for path in references if not (GODOT_ROOT / path).exists()]

    assert missing == []


def test_backend_url_is_centralized_in_api_config():
    offenders = []
    for script_path in GODOT_ROOT.rglob("*.gd"):
        text = script_path.read_text(encoding="utf-8")
        if "127.0.0.1:8000" in text and script_path.name != "api_config.gd":
            offenders.append(script_path.relative_to(GODOT_ROOT).as_posix())

    assert offenders == []
