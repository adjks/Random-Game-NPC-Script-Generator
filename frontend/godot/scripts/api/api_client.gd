extends Node

signal chat_response_received(npc_id: String, payload: Dictionary)
signal chat_error(npc_id: String, error_message: String)
signal npc_status_received(statuses: Array)
signal npc_list_received(npcs: Array)

var http_chat: HTTPRequest
var http_status: HTTPRequest
var http_npcs: HTTPRequest
var http_relationship: HTTPRequest
var http_health: HTTPRequest
var pending_chat_npc_id: String = ""


func _ready() -> void:
	http_chat = _new_request(_on_chat_request_completed)
	http_status = _new_request(_on_status_request_completed)
	http_npcs = _new_request(_on_npcs_request_completed)
	http_relationship = HTTPRequest.new()
	http_health = HTTPRequest.new()
	add_child(http_relationship)
	add_child(http_health)
	Config.log_info("APIClient ready")


func health() -> Dictionary:
	return await _one_shot_request(http_health, Config.API_HEALTH)


func get_npcs() -> Dictionary:
	return await _one_shot_request(http_npcs, Config.API_NPCS)


func get_statuses() -> Dictionary:
	return await _one_shot_request(http_status, Config.API_NPC_STATUS)


func get_relationship(npc_id: String, player_id: String) -> Dictionary:
	return await _one_shot_request(http_relationship, Config.relationship_url(npc_id, player_id))


func chat(npc_id: String, player_id: String, message: String) -> Dictionary:
	var body: String = JSON.stringify({
		"npc_id": npc_id,
		"player_id": player_id,
		"message": message,
	})
	return await _fresh_request(
		Config.chat_url(),
		HTTPClient.METHOD_POST,
		body,
		PackedStringArray(["Content-Type: application/json"])
	)


func send_chat(npc_id: String, player_id: String, message: String) -> void:
	pending_chat_npc_id = npc_id
	var body: String = JSON.stringify({
		"npc_id": npc_id,
		"player_id": player_id,
		"message": message,
	})
	var error: int = http_chat.request(
		Config.chat_url(),
		PackedStringArray(["Content-Type: application/json"]),
		HTTPClient.METHOD_POST,
		body
	)
	if error != OK:
		chat_error.emit(npc_id, "Backend unavailable")


func request_npcs() -> void:
	var error: int = http_npcs.request(Config.API_NPCS)
	if error != OK:
		Config.log_error("Failed to request NPC list")


func request_statuses() -> void:
	var error: int = http_status.request(Config.API_NPC_STATUS)
	if error != OK:
		Config.log_error("Failed to request NPC statuses")


func _new_request(callback: Callable) -> HTTPRequest:
	var request: HTTPRequest = HTTPRequest.new()
	add_child(request)
	request.request_completed.connect(callback)
	return request


func _fresh_request(
	url: String,
	method: int = HTTPClient.METHOD_GET,
	body: String = "",
	headers: PackedStringArray = PackedStringArray()
) -> Dictionary:
	var request: HTTPRequest = HTTPRequest.new()
	add_child(request)
	var result: Dictionary = await _one_shot_request(request, url, method, body, headers)
	request.queue_free()
	return result


func _one_shot_request(
	request: HTTPRequest,
	url: String,
	method: int = HTTPClient.METHOD_GET,
	body: String = "",
	headers: PackedStringArray = PackedStringArray()
) -> Dictionary:
	var error: int = request.request(url, headers, method, body)
	if error != OK:
		return {"ok": false, "error": "Backend request failed before sending: %s" % error}

	var response = await request.request_completed
	var result_code: int = response[0]
	var http_status: int = response[1]
	var response_body: PackedByteArray = response[3]
	return _parse_response(result_code, http_status, response_body)


func _on_chat_request_completed(result: int, response_code: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
	var parsed: Dictionary = _parse_response(result, response_code, body)
	if parsed.get("ok", false):
		chat_response_received.emit(pending_chat_npc_id, parsed["data"])
	else:
		chat_error.emit(pending_chat_npc_id, str(parsed.get("error", "Chat failed")))


func _on_status_request_completed(result: int, response_code: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
	var parsed: Dictionary = _parse_response(result, response_code, body)
	if parsed.get("ok", false) and parsed["data"] is Array:
		npc_status_received.emit(parsed["data"])


func _on_npcs_request_completed(result: int, response_code: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
	var parsed: Dictionary = _parse_response(result, response_code, body)
	if parsed.get("ok", false) and parsed["data"] is Array:
		npc_list_received.emit(parsed["data"])


func _parse_response(result_code: int, http_status: int, response_body: PackedByteArray) -> Dictionary:
	if result_code != HTTPRequest.RESULT_SUCCESS:
		return {
			"ok": false,
			"error": "Backend unavailable (Godot HTTP result %s, status %s)" % [
				result_code,
				http_status,
			],
		}

	var text: String = response_body.get_string_from_utf8()
	var parsed = JSON.parse_string(text)
	if parsed == null:
		return {"ok": false, "error": "Invalid backend response"}

	if http_status < 200 or http_status >= 300:
		return {"ok": false, "error": _extract_error(parsed)}

	return {"ok": true, "data": parsed}


func _extract_error(payload: Variant) -> String:
	if payload is Dictionary:
		var detail = payload.get("detail", payload.get("error", "Chat failed"))
		if detail is Dictionary:
			return str(detail.get("message", detail.get("error", "Chat failed")))
		return str(detail)
	return "Chat failed"
