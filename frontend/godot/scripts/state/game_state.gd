extends Node
class_name GameState

var player_id: String = "player_001"
var npcs: Dictionary = {}
var statuses: Dictionary = {}
var current_npc_id: String = ""


func set_npcs(npc_list: Array) -> void:
	npcs.clear()
	for npc in npc_list:
		if npc is Dictionary and npc.has("npc_id"):
			npcs[str(npc["npc_id"])] = npc


func set_statuses(status_list: Array) -> void:
	statuses.clear()
	for status in status_list:
		if status is Dictionary and status.has("npc_id"):
			statuses[str(status["npc_id"])] = status


func get_npc(npc_id: String) -> Dictionary:
	return npcs.get(npc_id, {})


func get_status(npc_id: String) -> Dictionary:
	return statuses.get(npc_id, {})
