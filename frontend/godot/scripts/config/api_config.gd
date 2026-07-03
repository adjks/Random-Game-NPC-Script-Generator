extends Node

const BASE_URL: String = "http://127.0.0.1:8000"
const API_HEALTH: String = BASE_URL + "/health"
const API_NPCS: String = BASE_URL + "/npcs"
const API_NPC_STATUS: String = BASE_URL + "/npcs/status"
const PLAYER_ID: String = "player_001"
const NPC_STATUS_UPDATE_INTERVAL: float = 30.0
const DEBUG_MODE: bool = true


func chat_url() -> String:
	return BASE_URL + "/chat"


func relationship_url(npc_id: String, player_id: String) -> String:
	return BASE_URL + "/npcs/%s/relationship?player_id=%s" % [
		npc_id.uri_encode(),
		player_id.uri_encode(),
	]


func log_info(message: String) -> void:
	if DEBUG_MODE:
		print("[INFO] ", message)


func log_error(message: String) -> void:
	print("[ERROR] ", message)
