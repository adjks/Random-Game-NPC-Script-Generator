extends CharacterBody2D
class_name PlayerController

signal interact_requested(npc_id: String)
signal interactable_changed(npc_name: String)
signal interactable_cleared()

@export var speed: float = 120.0

var nearby_npcs: Array[Node] = []
var current_interactable: Node = null


func _ready() -> void:
	$InteractionArea.area_entered.connect(_on_interaction_area_entered)
	$InteractionArea.area_exited.connect(_on_interaction_area_exited)


func _physics_process(_delta: float) -> void:
	var input_vector: Vector2 = Vector2(
		Input.get_action_strength("move_right") - Input.get_action_strength("move_left"),
		Input.get_action_strength("move_down") - Input.get_action_strength("move_up")
	)
	velocity = input_vector.normalized() * speed
	move_and_slide()
	_update_current_interactable()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("interact") and current_interactable != null:
		var npc_id: String = str(current_interactable.get("npc_id"))
		if not npc_id.is_empty():
			interact_requested.emit(npc_id)


func _on_interaction_area_entered(area: Area2D) -> void:
	if area.is_in_group("npc"):
		nearby_npcs.append(area)
		_update_current_interactable()


func _on_interaction_area_exited(area: Area2D) -> void:
	nearby_npcs.erase(area)
	_update_current_interactable()


func _update_current_interactable() -> void:
	var nearest: Node = null
	var nearest_distance: float = INF
	for npc in nearby_npcs:
		if not is_instance_valid(npc):
			continue
		var distance: float = global_position.distance_squared_to(npc.global_position)
		if distance < nearest_distance:
			nearest = npc
			nearest_distance = distance

	if nearest == current_interactable:
		return

	current_interactable = nearest
	if current_interactable == null:
		interactable_cleared.emit()
	else:
		interactable_changed.emit(str(current_interactable.get("npc_name")))
