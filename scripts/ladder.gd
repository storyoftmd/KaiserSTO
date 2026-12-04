@tool
extends Area2D
class_name Ladder
## A ladder or rope the player can climb with Up/Down.
## Put its position (the top) about 8 pixels above the platform it leads to,
## and set `height` so the bottom touches the floor below.

@export var height := 200.0:
	set(value):
		height = value
		_rebuild()
@export var color := Color(0.55, 0.38, 0.2):
	set(value):
		color = value
		queue_redraw()


func _ready() -> void:
	collision_layer = 8  # layer 4 = ladders
	collision_mask = 0
	monitoring = false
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
	draw_line(Vector2(-10, 0), Vector2(-10, height), color, 3.0)
	draw_line(Vector2(10, 0), Vector2(10, height), color, 3.0)
	var y := 8.0
	while y < height:
		draw_line(Vector2(-10, y), Vector2(10, y), color.lightened(0.15), 3.0)
		y += 16.0
