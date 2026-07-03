extends Control
class_name InteractionHint


func _ready() -> void:
	hide_hint()


func show_for_npc(npc_name: String) -> void:
	$Panel/Label.text = "Press E to talk to %s" % npc_name
	visible = true


func hide_hint() -> void:
	visible = false
