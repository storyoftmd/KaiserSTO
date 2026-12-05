extends CharacterBody2D
class_name Player
## The hero you control: walking, jumping, ladders, attacks, skills, HP/MP/EXP.
## The node's position is at the hero's feet.

signal message(text: String)

# --- Movement feel (try tweaking these in the Inspector!) ---
@export var walk_speed := 190.0
@export var jump_velocity := -500.0
@export var gravity := 1400.0
@export var max_fall_speed := 900.0
@export var climb_speed := 130.0

# --- Starting stats ---
@export var level := 1
@export var max_hp := 50
@export var max_mp := 30
@export var attack_power := 10

const PLATFORM_LAYER := 2
const ARC_SLASH_MP := 8
const MEND_MP := 15

var hp := 0
var mp := 0
var experience := 0
var facing := 1

var _ladder: Ladder = null
var _cooldown := 0.0
var _action_lock := 0.0
var _knockback := 0.0
var _invincible := 0.0
var _drop_through := 0.0
var _regen := 0.0
var _dead := false
var _spawn_point := Vector2.ZERO

@onready var visual: PlayerVisual = $Visual
@onready var attack_area: Area2D = $AttackArea
@onready var skill_area: Area2D = $SkillArea
@onready var ladder_sensor: Area2D = $LadderSensor
@onready var hurtbox: Area2D = $Hurtbox


func _ready() -> void:
	hp = max_hp
	mp = max_mp
	_spawn_point = global_position


func exp_to_next_level() -> int:
	return int(round(12.0 * pow(level, 1.5)))


func _physics_process(delta: float) -> void:
	if _dead:
		return
	_tick_timers(delta)
	if _ladder:
		_climb()
	else:
		_walk_and_jump(delta)
	_update_facing()
	visual.update_animation(is_on_floor() or _ladder != null, velocity)
	_check_monster_contact()
	_handle_combat_input()


func _tick_timers(delta: float) -> void:
	_cooldown = maxf(_cooldown - delta, 0.0)
	_action_lock = maxf(_action_lock - delta, 0.0)
	_knockback = maxf(_knockback - delta, 0.0)
	_invincible = maxf(_invincible - delta, 0.0)
	_drop_through = maxf(_drop_through - delta, 0.0)
	if _ladder == null and _drop_through <= 0.0:
		set_collision_mask_value(PLATFORM_LAYER, true)
	var blink := _invincible > 0.0 and int(_invincible * 15.0) % 2 == 0
	visual.modulate.a = 0.35 if blink else 1.0
	_regen += delta
	if _regen >= 3.0:
		_regen = 0.0
		hp = mini(hp + 1 + int(level / 2.0), max_hp)
		mp = mini(mp + 2, max_mp)


# ---------------------------------------------------------------- movement

func _walk_and_jump(delta: float) -> void:
	velocity.y = minf(velocity.y + gravity * delta, max_fall_speed)
	var dir := Input.get_axis("move_left", "move_right")
	if _knockback > 0.0:
		pass  # keep flying back from the hit
	elif _action_lock > 0.0 and is_on_floor():
		velocity.x = 0.0  # you plant your feet while swinging
	else:
		velocity.x = dir * walk_speed
		if dir != 0.0:
			facing = int(signf(dir))

	if _knockback <= 0.0:
		if Input.is_action_pressed("move_up"):
			_try_grab_ladder(true)
		elif Input.is_action_pressed("move_down") and is_on_floor():
			_try_grab_ladder(false)
		if _ladder:
			return
		if Input.is_action_just_pressed("jump") and is_on_floor():
			if Input.is_action_pressed("move_down"):
				# Drop down through a floating platform.
				_drop_through = 0.25
				set_collision_mask_value(PLATFORM_LAYER, false)
			else:
				velocity.y = jump_velocity
	move_and_slide()


func _try_grab_ladder(going_up: bool) -> void:
	for area in ladder_sensor.get_overlapping_areas():
		var ladder := area as Ladder
		if ladder == null:
			continue
		var feet := global_position.y
		var can_go := feet > ladder.top_y() + 20.0 if going_up else feet < ladder.bottom_y() - 20.0
		if can_go:
			_ladder = ladder
			global_position.x = ladder.global_position.x
			velocity = Vector2.ZERO
			set_collision_mask_value(PLATFORM_LAYER, false)
			visual.climbing = true
			return


func _climb() -> void:
	var dir := Input.get_axis("move_up", "move_down")
	if Input.is_action_just_pressed("jump"):
		var side := Input.get_axis("move_left", "move_right")
		if side != 0.0:
			_release_ladder()
			facing = int(signf(side))
			velocity = Vector2(side * walk_speed, jump_velocity * 0.6)
			return
	velocity = Vector2(0.0, dir * climb_speed)
	move_and_slide()
	var feet := global_position.y
	if feet <= _ladder.top_y():
		global_position.y = _ladder.top_y()
		_release_ladder()
	elif dir > 0.0 and (feet >= _ladder.bottom_y() - 1.0 or is_on_floor()):
		global_position.y = minf(feet, _ladder.bottom_y() - 1.0)
		_release_ladder()


func _release_ladder() -> void:
	_ladder = null
	visual.climbing = false


func _update_facing() -> void:
	visual.scale.x = facing
	attack_area.position = Vector2(facing * 40.0, -24.0)
	skill_area.position = Vector2(facing * 110.0, -30.0)


# ---------------------------------------------------------------- combat

func _handle_combat_input() -> void:
	if _ladder or _knockback > 0.0 or _cooldown > 0.0:
		return
	if Input.is_action_pressed("attack"):
		_basic_attack()
	elif Input.is_action_pressed("skill_1"):
		_arc_slash()
	elif Input.is_action_just_pressed("skill_2"):
		_mend()


func _basic_attack() -> void:
	_cooldown = 0.45
	_action_lock = 0.3
	visual.play_swing()
	SlashFx.spawn(get_parent(), global_position + Vector2(facing * 30.0, -26.0), 34.0, facing, Color(1, 1, 1, 0.8))
	for monster: Monster in _targets(attack_area, 1):
		var roll := _roll_damage(1.0)
		monster.take_damage(roll.amount, roll.crit, global_position.x, 0)


## Skill 1: a wide slash that hits up to 4 monsters twice.
func _arc_slash() -> void:
	if mp < ARC_SLASH_MP:
		if Input.is_action_just_pressed("skill_1"):
			_say("Not enough MP for Arc Slash.")
		return
	mp -= ARC_SLASH_MP
	_cooldown = 0.7
	_action_lock = 0.45
	visual.play_swing()
	SlashFx.spawn(get_parent(), global_position + Vector2(facing * 70.0, -30.0), 100.0, facing, Color(0.55, 0.85, 1.0, 0.9))
	for monster: Monster in _targets(skill_area, 4):
		for hit in 2:
			if monster.is_dead():
				break
			var roll := _roll_damage(0.9)
			monster.take_damage(roll.amount, roll.crit, global_position.x, hit)


## Skill 2: heal yourself.
func _mend() -> void:
	if mp < MEND_MP:
		_say("Not enough MP for Mend.")
		return
	mp -= MEND_MP
	_cooldown = 0.5
	var heal := int(max_hp * 0.35)
	hp = mini(hp + heal, max_hp)
	DamageNumber.spawn(get_parent(), global_position + Vector2(0, -70), "+%d" % heal, Color(0.45, 1.0, 0.5))


func _targets(area: Area2D, max_count: int) -> Array:
	var found: Array = []
	for body in area.get_overlapping_bodies():
		if body is Monster and not body.is_dead():
			found.append(body)
	var my_x := global_position.x
	found.sort_custom(func(a: Node2D, b: Node2D) -> bool:
		return absf(a.global_position.x - my_x) < absf(b.global_position.x - my_x))
	return found.slice(0, max_count)


func _roll_damage(multiplier: float) -> Dictionary:
	var amount := attack_power * multiplier * randf_range(0.85, 1.15)
	var crit := randf() < 0.12
	if crit:
		amount *= 1.6
	return {"amount": maxi(1, int(round(amount))), "crit": crit}


func _check_monster_contact() -> void:
	if _invincible > 0.0:
		return
	for body in hurtbox.get_overlapping_bodies():
		if body is Monster and not body.is_dead():
			_take_hit(body.touch_damage, body.global_position.x)
			return


func _take_hit(amount: int, from_x: float) -> void:
	hp = maxi(hp - amount, 0)
	DamageNumber.spawn(get_parent(), global_position + Vector2(0, -70), str(amount), Color(0.8, 0.45, 1.0))
	_invincible = 1.2
	_knockback = 0.3
	if _ladder:
		_release_ladder()
	var away := signf(global_position.x - from_x)
	if away == 0.0:
		away = -facing
	velocity = Vector2(away * 220.0, -260.0)
	if hp <= 0:
		_faint()


func _faint() -> void:
	_dead = true
	var lost := int(experience * 0.1)
	experience -= lost
	_say("You fainted and lost %d EXP. Returning to town..." % lost)
	visual.modulate = Color(1, 1, 1, 0.3)
	velocity = Vector2.ZERO
	await get_tree().create_timer(2.0).timeout
	global_position = _spawn_point
	hp = max_hp
	mp = max_mp
	_invincible = 2.0
	visual.modulate = Color.WHITE
	_dead = false


# ---------------------------------------------------------------- progression

func gain_exp(amount: int) -> void:
	experience += amount
	_say("+%d EXP" % amount)
	while experience >= exp_to_next_level():
		experience -= exp_to_next_level()
		level += 1
		max_hp += 18
		max_mp += 10
		attack_power += 3
		hp = max_hp
		mp = max_mp
		_say("Level up! You are now level %d." % level)
		DamageNumber.spawn(get_parent(), global_position + Vector2(0, -95), "LEVEL UP!", Color(1.0, 0.85, 0.2), 34)


func _say(text: String) -> void:
	message.emit(text)
