extends RefCounted
class_name ApiModels


static func npc_by_id(npcs: Array) -> Dictionary:
	var result: Dictionary = {}
	for npc in npcs:
		if npc is Dictionary and npc.has("npc_id"):
			result[str(npc["npc_id"])] = npc
	return result


static func status_by_npc_id(statuses: Array) -> Dictionary:
	var result: Dictionary = {}
	for status in statuses:
		if status is Dictionary and status.has("npc_id"):
			result[str(status["npc_id"])] = status
	return result


static func relationship_label(relationship: Dictionary) -> String:
	var level: String = str(relationship.get("level", "stranger"))
	var score: int = int(relationship.get("score", 0))
	return "%s (%d)" % [level.capitalize(), score]
