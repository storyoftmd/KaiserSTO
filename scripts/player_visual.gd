@tool
extends Node2D
class_name PlayerVisual
## The hero's look, built from stacked pixel-art layers:
##   body -> outfit -> hand -> face -> hair -> weapon
## Change the options in the Inspector (select Player > Visual) to try other
## looks. This is the base for a character creator later.
##
## Each layer is a sheet in art/hero/ with 64x80 frames: one row per
## animation (idle, walk, jump, attack, climb), up to 4 frames per row.

const FRAME := Vector2i(64, 80)
const FEET_Y := 78  # pixel row where the feet touch the ground
const ANIMS := {
	# name: [row, frames, frames per second, loops]
	"idle": [0, 3, 2.5, true],
	"walk": [1, 4, 8.0, true],
	"jump": [2, 1, 1.0, false],
	"attack": [3, 3, 12.0, false],
	"climb": [4, 2, 6.0, true],
}

## TEMPORARY: show the downloaded mech (art/mech/) instead of the chibi hero.
## Untick this to switch back to the chibi hero.
@export var use_mech := true:
	set(value):
		use_mech = value
		_rebuild()
@export_enum("blue", "red", "yellow") var mech_color := "blue":
	set(value):
		mech_color = value
		_rebuild()

@export_enum("spiky", "swept", "long") var hair_style := "spiky":
	set(value):
		hair_style = value
		_rebuild()
@export var hair_color := Color(0.78, 0.5, 0.3):
	set(value):
		hair_color = value
		_rebuild()
@export_enum("bright", "fierce") var face := "bright":
	set(value):
		face = value
		_rebuild()
@export_enum("adventurer", "robe", "shadow") var outfit := "adventurer":
	set(value):
		outfit = value
		_rebuild()
@export_enum("sword", "staff", "none") var weapon := "sword":
	set(value):
		weapon = value
		_rebuild()
@export var skin_tint := Color.WHITE:
	set(value):
		skin_tint = value
		_rebuild()

var climbing := false
var _attacking := false
var _layers: Array[AnimatedSprite2D] = []
var _frames_cache := {}
var _anim_offsets := {}

# Mech sheets: name -> [file suffix, frame width, frame height, frames, fps, loops, feet row]
const MECH_ANIMS := {
	"idle": ["idle", 128, 128, 1, 1.0, true, 95],
	"walk": ["run", 96, 96, 8, 12.0, true, 80],
	"jump": ["run", 96, 96, 1, 1.0, false, 80],
	"attack": ["shoot", 96, 112, 4, 14.0, false, 81],
	"climb": ["idle", 128, 128, 1, 1.0, true, 95],
}


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_rebuild()


func _rebuild() -> void:
	if not is_inside_tree():
		return
	for layer in _layers:
		layer.queue_free()
	_layers.clear()
	_anim_offsets.clear()
	if use_mech:
		_build_mech()
		return
	var parts := [
		["body", skin_tint],
		["outfit_" + outfit, Color.WHITE],
		["hand", skin_tint],
		["face_" + face, Color.WHITE],
		["hair_" + hair_style, hair_color],
	]
	if weapon != "none":
		parts.append(["weapon_" + weapon, Color.WHITE])
	for part: Array in parts:
		var path := "res://art/hero/%s.png" % part[0]
		if not ResourceLoader.exists(path):
			push_warning("Missing hero layer: " + path)
			continue
		var sprite := AnimatedSprite2D.new()
		sprite.sprite_frames = _frames_for(path)
		sprite.centered = true
		sprite.offset = Vector2(0, FRAME.y / 2.0 - FEET_Y)
		sprite.self_modulate = part[1]
		add_child(sprite)
		_layers.append(sprite)
	if not _layers.is_empty():
		_layers[0].animation_finished.connect(_on_animation_finished)
	_play("idle")


func _build_mech() -> void:
	var frames := SpriteFrames.new()
	for anim_name: String in MECH_ANIMS:
		var info: Array = MECH_ANIMS[anim_name]
		var path := "res://art/mech/%s_mech_%s.png" % [mech_color, info[0]]
		if not ResourceLoader.exists(path):
			push_warning("Missing mech sheet: " + path)
			continue
		var sheet: Texture2D = load(path)
		frames.add_animation(anim_name)
		frames.set_animation_speed(anim_name, info[4])
		frames.set_animation_loop(anim_name, info[5])
		for i in int(info[3]):
			var atlas := AtlasTexture.new()
			atlas.atlas = sheet
			atlas.region = Rect2(i * int(info[1]), 0, info[1], info[2])
			frames.add_frame(anim_name, atlas)
		_anim_offsets[anim_name] = Vector2(0, float(info[2]) / 2.0 - float(info[6]))
	var sprite := AnimatedSprite2D.new()
	sprite.sprite_frames = frames
	sprite.centered = true
	add_child(sprite)
	_layers.append(sprite)
	sprite.animation_finished.connect(_on_animation_finished)
	_play("idle")


func _frames_for(path: String) -> SpriteFrames:
	if _frames_cache.has(path):
		return _frames_cache[path]
	var sheet: Texture2D = load(path)
	var frames := SpriteFrames.new()
	for anim_name: String in ANIMS:
		var info: Array = ANIMS[anim_name]
		frames.add_animation(anim_name)
		frames.set_animation_speed(anim_name, info[2])
		frames.set_animation_loop(anim_name, info[3])
		for i in int(info[1]):
			var atlas := AtlasTexture.new()
			atlas.atlas = sheet
			atlas.region = Rect2(i * FRAME.x, int(info[0]) * FRAME.y, FRAME.x, FRAME.y)
			frames.add_frame(anim_name, atlas)
	_frames_cache[path] = frames
	return frames


func _play(anim: String) -> void:
	for layer in _layers:
		layer.play(anim)
		layer.frame = 0
		if _anim_offsets.has(anim):
			layer.offset = _anim_offsets[anim]


func _set_speed(value: float) -> void:
	for layer in _layers:
		layer.speed_scale = value


func _current() -> StringName:
	return _layers[0].animation if not _layers.is_empty() else &""


## Called by the player every physics frame to pick the right animation.
func update_animation(on_floor: bool, vel: Vector2) -> void:
	if _attacking or _layers.is_empty():
		return
	var anim := "idle"
	if climbing:
		anim = "climb"
	elif not on_floor:
		anim = "jump"
	elif absf(vel.x) > 5.0:
		anim = "walk"
	if _current() != anim:
		_play(anim)
	_set_speed(0.0 if climbing and absf(vel.y) < 1.0 else 1.0)


func play_swing() -> void:
	_attacking = true
	_set_speed(1.0)
	_play("attack")


func _on_animation_finished() -> void:
	if _current() == &"attack":
		_attacking = false
