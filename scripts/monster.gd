extends CharacterBody2D
class_name Monster
## A roaming monster. It wanders its platform, turns at edges,
## chases you for a while after you hit it, and gives EXP when defeated.

signal died(monster: Monster)

@export var monster_name := "Mossblob"
@export var max_hp := 40
@export var touch_damage := 6
@export var exp_reward := 5
@export var walk_speed := 45.0
@export var body_color := Color(0.4, 0.75, 0.35)
@export var body_size := Vector2(38, 30)

const GRAVITY := 1400.0

var hp := 0
var _dir := -1
var _idle := false
var _think_time := 0.0
var _hurt := 0.0
var _aggro: Node2D = null
var _aggro_time := 0.0
var _dead := false
var _bar_time := 0.0

@onready var visual: BlobVisual = $Visual
@onready var edge_ray: RayCast2D = $EdgeRay
@onready var name_label: Label = $NameLabel


func _ready() -> void:
	hp = max_hp
	_dir = -1 if randf() < 0.5 else 1
	visual.color = body_color
	visual.size = body_size
	name_label.text = monster_name


func is_dead() -> bool:
	return _dead


func _physics_process(delta: float) -> void:
	if _dead:
		return
	velocity.y = minf(velocity.y + GRAVITY * delta, 900.0)
	if _hurt > 0.0:
		_hurt -= delta
		velocity.x = move_toward(velocity.x, 0.0, 800.0 * delta)
	else:
		_decide(delta)
	move_and_slide()
	visual.scale.x = _dir
	if _bar_time > 0.0:
		_bar_time -= delta
		if _bar_time <= 0.0:
			queue_redraw()


func _decide(delta: float) -> void:
	var chasing := _aggro_time > 0.0 and is_instance_valid(_aggro)
	if chasing:
		_aggro_time -= delta
		var dx := _aggro.global_position.x - global_position.x
		_idle = absf(dx) <= 8.0
		if not _idle:
			_dir = int(signf(dx))
	else:
		_think_time -= delta
		if _think_time <= 0.0:
			_think_time = randf_range(1.5, 4.0)
			_idle = randf() < 0.3
			if randf() < 0.4:
				_dir = -_dir
	# Don't walk off the edge of the platform or into walls.
	edge_ray.position.x = (body_size.x * 0.5 + 4.0) * _dir
	edge_ray.force_raycast_update()
	if is_on_floor() and (not edge_ray.is_colliding() or is_on_wall()):
		if chasing:
			_idle = true
		else:
			_dir = -_dir
	velocity.x = 0.0 if _idle else _dir * walk_speed


func take_damage(amount: int, crit: bool, from_x: float, stack_index: int) -> void:
	if _dead:
		return
	hp -= amount
	var color := Color(1.0, 0.3, 0.3) if crit else Color(1.0, 0.72, 0.2)
	var pos := global_position + Vector2(0, -body_size.y - 24.0 - stack_index * 28.0)
	DamageNumber.spawn(get_parent(), pos, str(amount), color, 34 if crit else 26)
	_bar_time = 5.0
	queue_redraw()
	visual.flash = 0.8
	create_tween().tween_property(visual, "flash", 0.0, 0.2)
	_hurt = 0.2
	velocity.x = signf(global_position.x - from_x) * 140.0
	_aggro = get_tree().get_first_node_in_group("player") as Node2D
	_aggro_time = 6.0
	if hp <= 0:
		_die()


func _die() -> void:
	_dead = true
	hp = 0
	set_deferred("collision_layer", 0)
	queue_redraw()
	died.emit(self)
	var player := get_tree().get_first_node_in_group("player")
	if player and player.has_method("gain_exp"):
		player.gain_exp(exp_reward)
	var tween := create_tween()
	tween.tween_property(self, "modulate:a", 0.0, 0.5)
	tween.tween_callback(queue_free)


func _draw() -> void:
	# Small HP bar over the head, shown for a few seconds after a hit.
	if _bar_time <= 0.0 or _dead:
		return
	var w := 44.0
	var y := -body_size.y - 12.0
	draw_rect(Rect2(-w / 2.0 - 1.0, y - 1.0, w + 2.0, 7.0), Color.BLACK)
	draw_rect(Rect2(-w / 2.0, y, w * float(hp) / max_hp, 5.0), Color(0.9, 0.2, 0.2))
