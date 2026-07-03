extends Node2D
class_name CyberTown

signal npc_interaction_requested(npc_profile: Dictionary)
signal interactable_changed(npc_name: String)
signal interactable_cleared()
signal backend_error(message: String)

const TILE_SIZE: int = 32
const MAP_WIDTH: int = 40
const MAP_HEIGHT: int = 25
const TILE_SOURCE_ID: int = 0
const OFFICE_WIDTH: float = 912.0 * 1.35
const OFFICE_HEIGHT: float = 642.0 * 1.35

const ApiModelsScript: GDScript = preload("res://scripts/api/api_models.gd")
const NPCSpawnerScript: GDScript = preload("res://scripts/world/npc_spawner.gd")

var game_state: Node
var api_client: Node
var npc_nodes: Dictionary = {}
var npc_spawner: Node
var _is_setup: bool = false


func setup(state: Node, client: Node) -> void:
	game_state = state
	api_client = client
	_is_setup = true
	if is_inside_tree():
		await load_initial_state()


func _ready() -> void:
	_setup_office_collision()
	npc_spawner = NPCSpawnerScript.new()
	add_child(npc_spawner)
	$Player.interact_requested.connect(_on_player_interact_requested)
	$Player.interactable_changed.connect(_on_player_interactable_changed)
	$Player.interactable_cleared.connect(_on_player_interactable_cleared)
	if _is_setup:
		await load_initial_state()


func load_initial_state() -> void:
	if api_client == null or game_state == null:
		return
	var health: Dictionary = await api_client.health()
	if not health.get("ok", false):
		backend_error.emit(str(health.get("error", "Backend unavailable")))
		_spawn_fallback_npcs()
		return

	var npc_result: Dictionary = await api_client.get_npcs()
	var status_result: Dictionary = await api_client.get_statuses()
	if not npc_result.get("ok", false):
		backend_error.emit(str(npc_result.get("error", "Failed to load NPCs")))
		_spawn_fallback_npcs()
		return

	var npc_list: Array = npc_result.get("data", [])
	var status_list: Array = []
	if status_result.get("ok", false):
		status_list = status_result.get("data", [])
	game_state.set_npcs(npc_list)
	game_state.set_statuses(status_list)
	npc_nodes = npc_spawner.spawn_all($NPCContainer, npc_list, game_state.statuses)


func get_npc_profile(npc_id: String) -> Dictionary:
	var profile: Dictionary = {}
	if game_state != null:
		profile = game_state.get_npc(npc_id)
	if profile.is_empty() and npc_nodes.has(npc_id):
		profile = npc_nodes[npc_id].get_profile()
	if npc_nodes.has(npc_id):
		var node_profile: Dictionary = npc_nodes[npc_id].get_profile()
		for key in node_profile.keys():
			profile[key] = node_profile[key]
	return profile


func _on_player_interact_requested(npc_id: String) -> void:
	var profile: Dictionary = get_npc_profile(npc_id)
	if profile.is_empty():
		return
	game_state.current_npc_id = npc_id
	npc_interaction_requested.emit(profile)


func _on_player_interactable_changed(npc_name: String) -> void:
	interactable_changed.emit(npc_name)


func _on_player_interactable_cleared() -> void:
	interactable_cleared.emit()


func _spawn_fallback_npcs() -> void:
	var fallback_profiles: Array = [
		{"npc_id": "SV001", "name": "Shane", "emotion": "serious"},
		{"npc_id": "SV002", "name": "Sam", "emotion": "cheerful"},
		{"npc_id": "SV003", "name": "Abigail", "emotion": "curious"},
	]
	game_state.set_npcs(fallback_profiles)
	game_state.set_statuses([])
	npc_nodes = npc_spawner.spawn_all($NPCContainer, fallback_profiles, {})


func _setup_tiles() -> void:
	var texture: Texture2D = load("res://assets/tiles/cyber_town_tileset.png") as Texture2D
	var source: TileSetAtlasSource = TileSetAtlasSource.new()
	source.texture = texture
	source.texture_region_size = Vector2i(TILE_SIZE, TILE_SIZE)
	for index in range(6):
		source.create_tile(Vector2i(index, 0))

	var tile_set: TileSet = TileSet.new()
	tile_set.tile_size = Vector2i(TILE_SIZE, TILE_SIZE)
	tile_set.add_source(source, TILE_SOURCE_ID)
	$Ground.tile_set = tile_set
	$Decoration.tile_set = tile_set
	$Collision.tile_set = tile_set


func _paint_map() -> void:
	for x in range(MAP_WIDTH):
		for y in range(MAP_HEIGHT):
			var coord: Vector2i = Vector2i(x, y)
			var tile: Vector2i = Vector2i(1, 0)
			if y < 3 or y > MAP_HEIGHT - 3 or x < 2 or x > MAP_WIDTH - 3:
				tile = Vector2i(3, 0)
			elif y == 3:
				tile = Vector2i(2, 0)
			elif x > 13 and x < 26 and y > 8 and y < 16:
				tile = Vector2i(0, 0)
			elif y == 16 and x > 7 and x < 34:
				tile = Vector2i(4, 0)
			else:
				tile = Vector2i(1, 0)
			$Ground.set_cell(coord, TILE_SOURCE_ID, tile)

	for x in range(5, MAP_WIDTH - 5, 5):
		$Decoration.set_cell(Vector2i(x, 5), TILE_SOURCE_ID, Vector2i(5, 0))
		$Decoration.set_cell(Vector2i(x + 1, 5), TILE_SOURCE_ID, Vector2i(2, 0))
	for x in range(8, 34, 5):
		$Decoration.set_cell(Vector2i(x, 11), TILE_SOURCE_ID, Vector2i(4, 0))
		$Decoration.set_cell(Vector2i(x, 12), TILE_SOURCE_ID, Vector2i(3, 0))
	for x in range(16, 24):
		$Decoration.set_cell(Vector2i(x, 13), TILE_SOURCE_ID, Vector2i(4, 0))
	$Decoration.set_cell(Vector2i(15, 13), TILE_SOURCE_ID, Vector2i(2, 0))
	$Decoration.set_cell(Vector2i(24, 13), TILE_SOURCE_ID, Vector2i(5, 0))

	for x in range(MAP_WIDTH):
		for y in range(MAP_HEIGHT):
			if y < 3 or y > MAP_HEIGHT - 3 or x < 2 or x > MAP_WIDTH - 3:
				$Collision.set_cell(Vector2i(x, y), TILE_SOURCE_ID, Vector2i(3, 0))


func _setup_collision_bodies() -> void:
	var bodies: Array = [
		Rect2(0, 0, MAP_WIDTH * TILE_SIZE, 3 * TILE_SIZE),
		Rect2(0, (MAP_HEIGHT - 2) * TILE_SIZE, MAP_WIDTH * TILE_SIZE, 2 * TILE_SIZE),
		Rect2(0, 0, 2 * TILE_SIZE, MAP_HEIGHT * TILE_SIZE),
		Rect2((MAP_WIDTH - 2) * TILE_SIZE, 0, 2 * TILE_SIZE, MAP_HEIGHT * TILE_SIZE),
	]
	for rect in bodies:
		var body: StaticBody2D = StaticBody2D.new()
		var shape: CollisionShape2D = CollisionShape2D.new()
		var rectangle: RectangleShape2D = RectangleShape2D.new()
		rectangle.size = rect.size
		shape.shape = rectangle
		shape.position = rect.position + rect.size / 2.0
		body.add_child(shape)
		$CollisionBodies.add_child(body)


func _setup_office_collision() -> void:
	var bodies: Array = [
		Rect2(0, -16, OFFICE_WIDTH, 32),
		Rect2(0, OFFICE_HEIGHT - 16, OFFICE_WIDTH, 32),
		Rect2(-16, 0, 32, OFFICE_HEIGHT),
		Rect2(OFFICE_WIDTH - 16, 0, 32, OFFICE_HEIGHT),
		Rect2(0, 0, 140, OFFICE_HEIGHT),
		Rect2(720, 260, 280, 110),
		Rect2(335, 600, 220, 80),
		Rect2(540, 455, 180, 90),
	]
	for rect in bodies:
		var body: StaticBody2D = StaticBody2D.new()
		var shape: CollisionShape2D = CollisionShape2D.new()
		var rectangle: RectangleShape2D = RectangleShape2D.new()
		rectangle.size = rect.size
		shape.shape = rectangle
		shape.position = rect.position + rect.size / 2.0
		body.add_child(shape)
		$CollisionBodies.add_child(body)
