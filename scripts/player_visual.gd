@tool
extends AnimatedSprite2D
class_name PlayerVisual
## The hero's animated sprite. Frames come from the strips in art/hero_*.png
## (64x80 per frame, feet at the bottom). To use your own art, replace those
## PNGs with strips of the same frame size, or change FRAME_SIZE below.

const FRAME_SIZE := Vector2i(64, 80)
const FEET_Y := 78  # pixel row where the feet touch the ground
const ANIMS := {
	# name: [sheet, frames, frames per second, loops]
	"idle": [preload("res://art/hero_idle.png"), 2, 2.5, true],
	"walk": [preload("res://art/hero_walk.png"), 4, 9.0, true],
	"jump": [preload("res://art/hero_jump.png"), 1, 1.0, false],
	"attack": [preload("res://art/hero_attack.png"), 3, 12.0, false],
	"climb": [preload("res://art/hero_climb.png"), 2, 6.0, true],
}

var climbing := false
var _attacking := false


func _ready() -> void:
	sprite_frames = _build_frames()
	centered = true
	offset = Vector2(0, FRAME_SIZE.y / 2.0 - FEET_Y)
	play("idle")
	if not animation_finished.is_connected(_on_animation_finished):
		animation_finished.connect(_on_animation_finished)


func _build_frames() -> SpriteFrames:
	var frames := SpriteFrames.new()
	for anim_name: String in ANIMS:
		var info: Array = ANIMS[anim_name]
		var sheet: Texture2D = info[0]
		frames.add_animation(anim_name)
		frames.set_animation_speed(anim_name, info[2])
		frames.set_animation_loop(anim_name, info[3])
		for i in int(info[1]):
			var atlas := AtlasTexture.new()
			atlas.atlas = sheet
			atlas.region = Rect2(i * FRAME_SIZE.x, 0, FRAME_SIZE.x, FRAME_SIZE.y)
			frames.add_frame(anim_name, atlas)
	return frames


## Called by the player every physics frame to pick the right animation.
func update_animation(on_floor: bool, vel: Vector2) -> void:
	if _attacking:
		return
	var anim := "idle"
	if climbing:
		anim = "climb"
	elif not on_floor:
		anim = "jump"
	elif absf(vel.x) > 5.0:
		anim = "walk"
	if animation != anim:
		play(anim)
	speed_scale = 0.0 if climbing and absf(vel.y) < 1.0 else 1.0


func play_swing() -> void:
	_attacking = true
	speed_scale = 1.0
	play("attack")
	frame = 0


func _on_animation_finished() -> void:
	if animation == "attack":
		_attacking = false
