@tool
extends Marker2D
class_name MonsterSpawner
## Keeps a number of monsters alive around this point and respawns them.
## Place it on top of a platform. The yellow line in the editor shows the spawn range.

@export var monster_scene: PackedScene
@export var max_monsters := 3
@export var spawn_width := 300.0:
	set(value):
		spawn_width = value
		queue_redraw()
@export var respawn_delay := 7.0


func _ready() -> void:
	if Engine.is_editor_hint():
		return
	for i in max_monsters:
		_spawn.call_deferred()


func _spawn() -> void:
	if monster_scene == null:
		return
	var monster := monster_scene.instantiate() as Monster
	get_parent().add_child(monster)
	monster.global_position = global_position + Vector2(randf_range(-spawn_width, spawn_width) / 2.0, -2.0)
	monster.died.connect(_on_monster_died)


func _on_monster_died(_monster: Monster) -> void:
	await get_tree().create_timer(respawn_delay).timeout
	_spawn()


func _draw() -> void:
	if Engine.is_editor_hint():
		draw_line(Vector2(-spawn_width / 2.0, 0), Vector2(spawn_width / 2.0, 0), Color(1, 0.9, 0.2), 3.0)
