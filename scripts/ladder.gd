@tool
extends Area2D
class_name Ladder
## A rope ladder the player can climb with Up/Down.
## Put its position (the top) about 8 pixels above the platform it leads to,
## and set `height` so the bottom touches the floor below.

const TEXTURE := preload("res://art/tile_ladder.png")

@export var height := 200.0:
	set(value):
		height = value
		_rebuild()


func _ready() -> void:
	collision_layer = 8  # layer 4 = ladders
	collision_mask = 0
	monitoring = false
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	_rebuild()


func _rebuild() -> void:
	if not is_inside_tree():
		return
	var shape_node := get_node_or_null("Shape") as CollisionShape2D
	if shape_node == null:
		shape_node = CollisionShape2D.new()
		shape_node.name = "Shape"
		add_child(shape_node)
	var rect := RectangleShape2D.new()
	rect.size = Vector2(16, height)
	shape_node.shape = rect
	shape_node.position = Vector2(0, height / 2.0)
	queue_redraw()


func top_y() -> float:
	return global_position.y


func bottom_y() -> float:
	return global_position.y + height


func _draw() -> void:
	var w := TEXTURE.get_width()
	draw_texture_rect(TEXTURE, Rect2(-w / 2.0, -4, w, height + 4), true)
