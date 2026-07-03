extends PanelContainer
class_name DialoguePanel

const ApiModelsScript: GDScript = preload("res://scripts/api/api_models.gd")

var api_client: Node
var game_state: Node
var current_npc: Dictionary = {}
var is_waiting: bool = false


func setup(state: Node, client: Node) -> void:
	game_state = state
	api_client = client


func _ready() -> void:
	visible = false
	%SendButton.pressed.connect(_on_send_pressed)
	%CloseButton.pressed.connect(close)
	%MessageInput.text_submitted.connect(_on_message_submitted)


func open_for_npc(npc_profile: Dictionary) -> void:
	current_npc = npc_profile
	visible = true
	%NPCName.text = str(npc_profile.get("name", npc_profile.get("npc_id", "NPC")))
	var npc_display_name: String = %NPCName.text
	%DialogueHistory.clear()
	%DialogueHistory.append_text("[color=#74f7ff]System[/color]: Connected to %s.\n" % npc_display_name)
	%EmotionLabel.text = "Emotion: %s" % str(npc_profile.get("emotion", "neutral"))
	%RelationshipLabel.text = "Relationship: loading..."
	%MessageInput.text = ""
	%MessageInput.grab_focus()

	var npc_id: String = str(npc_profile.get("npc_id", ""))
	if not npc_id.is_empty():
		var relationship: Dictionary = await api_client.get_relationship(npc_id, game_state.player_id)
		if relationship.get("ok", false):
			%RelationshipLabel.text = "Relationship: %s" % ApiModelsScript.relationship_label(relationship["data"])
		else:
			%RelationshipLabel.text = "Relationship: unavailable"


func close() -> void:
	visible = false
	current_npc = {}


func append_player_message(text: String) -> void:
	%DialogueHistory.append_text("[color=#f76fff]You[/color]: %s\n" % text)


func append_npc_message(text: String, emotion: String) -> void:
	var npc_name: String = str(current_npc.get("name", "NPC"))
	%DialogueHistory.append_text("[color=#74f7ff]%s[/color]: %s\n" % [npc_name, text])
	%EmotionLabel.text = "Emotion: %s" % emotion


func _on_message_submitted(_text: String) -> void:
	_on_send_pressed()


func _on_send_pressed() -> void:
	if is_waiting:
		return
	var message: String = %MessageInput.text.strip_edges()
	if message.is_empty():
		return
	var npc_id: String = str(current_npc.get("npc_id", ""))
	if npc_id.is_empty():
		return

	append_player_message(message)
	%MessageInput.text = ""
	_set_loading(true)
	var result: Dictionary = await api_client.chat(npc_id, game_state.player_id, message)
	_set_loading(false)

	if not result.get("ok", false):
		_show_error(str(result.get("error", "Chat failed")))
		return

	var data: Dictionary = result["data"]
	append_npc_message(str(data.get("reply", "")), str(data.get("emotion", "neutral")))
	if data.has("relationship") and data["relationship"] is Dictionary:
		%RelationshipLabel.text = "Relationship: %s" % ApiModelsScript.relationship_label(data["relationship"])


func _set_loading(enabled: bool) -> void:
	is_waiting = enabled
	%SendButton.disabled = enabled
	%MessageInput.editable = not enabled
	if enabled:
		%SendButton.text = "..."
	else:
		%SendButton.text = "Send"


func _show_error(message: String) -> void:
	var clean: String = message
	if clean.to_lower().contains("langchain") or clean.to_lower().contains("api key"):
		clean = "LLM not configured"
	elif clean.to_lower().contains("backend unavailable"):
		clean = "%s. Start FastAPI at %s and retry." % [clean, Config.BASE_URL]
	%DialogueHistory.append_text("[color=#ff6565]Error[/color]: %s\n" % clean)
