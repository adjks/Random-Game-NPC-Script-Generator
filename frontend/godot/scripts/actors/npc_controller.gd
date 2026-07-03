extends Area2D
class_name NPCController

@export var npc_id: String = ""
@export var npc_name: String = "NPC"
@export var status: String = ""
@export var emotion: String = "neutral"

const DEFAULT_TEXTURE_PATH: String = "res://assets/sprites/npc_linus.png"
const NPC_TEXTURE_PATHS: Dictionary = {
	"SV001": "res://assets/sprites/npc_shane.png",
	"SV002": "res://assets/sprites/npc_sam.png",
	"SV003": "res://assets/sprites/npc_linus.png",
}


func _ready() -> void:
	add_to_group("npc")
	_apply_texture()
	_refresh_labels()


func setup(profile: Dictionary, status_data: Dictionary) -> void:
	npc_id = str(profile.get("npc_id", npc_id))
	npc_name = str(profile.get("name", npc_name))
	_apply_texture()
	set_status(status_data)
	_refresh_labels()


func set_status(status_data: Dictionary) -> void:
	status = str(status_data.get("status", status))
	emotion = str(status_data.get("emotion", emotion))
	_refresh_labels()


func get_profile() -> Dictionary:
	return {
		"npc_id": npc_id,
		"name": npc_name,
		"status": status,
		"emotion": emotion,
	}


func _refresh_labels() -> void:
	if has_node("NameLabel"):
		$NameLabel.text = npc_name
	if has_node("StatusBubble"):
		if status.is_empty():
			$StatusBubble.text = emotion
		else:
			$StatusBubble.text = status


func _apply_texture() -> void:
	if not has_node("Sprite2D"):
		return
	var texture_path: String = str(NPC_TEXTURE_PATHS.get(npc_id, DEFAULT_TEXTURE_PATH))
	var texture: Texture2D = load(texture_path) as Texture2D
	if texture != null:
		$Sprite2D.texture = texture
