extends Node
class_name NPCSpawner

const NPC_SCENE: PackedScene = preload("res://scenes/actors/NPC.tscn")

const SPAWN_POINTS: Dictionary = {
	"SV001": Vector2(270, 170),
	"SV002": Vector2(1080, 170),
	"SV003": Vector2(245, 500),
}

var _fallback_index: int = 0


func spawn_all(container: Node2D, profiles: Array, statuses: Dictionary) -> Dictionary:
	for child in container.get_children():
		child.queue_free()

	var spawned: Dictionary = {}
	_fallback_index = 0
	for profile in profiles:
		if not profile is Dictionary:
			continue
		var npc_id: String = str(profile.get("npc_id", ""))
		if npc_id.is_empty():
			continue
		var npc: NPCController = NPC_SCENE.instantiate()
		npc.position = _spawn_position(npc_id)
		npc.setup(profile, statuses.get(npc_id, {}))
		container.add_child(npc)
		spawned[npc_id] = npc
	return spawned


func _spawn_position(npc_id: String) -> Vector2:
	if SPAWN_POINTS.has(npc_id):
		return SPAWN_POINTS[npc_id]
	var column: int = _fallback_index % 6
	var row: int = int(_fallback_index / 6)
	_fallback_index += 1
	return Vector2(350 + column * 120, 430 + row * 88)
