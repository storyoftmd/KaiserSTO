@tool
extends AnimatedSprite2D
class_name MonsterVisual
## A monster's animated sprite, cut from a horizontal strip of frames.
## Set `sheet`, `frame_count` and `frame_size` in the Inspector.

@export var sheet: Texture2D:
	set(value):
		sheet = value
		_rebuild()
@export var frame_count := 3:
	set(value):
		frame_count = value
		_rebuild()
@export var frame_size := Vector2i(56, 48):
	set(value):
		frame_size = value
		_rebuild()
@export var feet_y := 46:  ## pixel row where the monster stands
	set(value):
		feet_y = value
		_rebuild()
@export var fps := 6.0:
	set(value):
		fps = value
		_rebuild()

## 0 = normal, 1 = fully white (used for the hit flash)
var flash := 0.0:
	set(value):
		flash = value
		self_modulate = Color.WHITE.lerp(Color(4, 4, 4), flash)


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_rebuild()


func set_moving(moving: bool) -> void:
	speed_scale = 1.0 if moving else 0.35


func _rebuild() -> void:
	if sheet == null:
		return
	var frames := SpriteFrames.new()
	frames.set_animation_speed("default", fps)
	for i in frame_count:
		var atlas := AtlasTexture.new()
		atlas.atlas = sheet
		atlas.region = Rect2(i * frame_size.x, 0, frame_size.x, frame_size.y)
		frames.add_frame("default", atlas)
	sprite_frames = frames
	centered = true
	offset = Vector2(0, frame_size.y / 2.0 - feet_y)
	frame = randi() % maxi(frame_count, 1)
	play("default")
