@tool
extends StaticBody2D
class_name Platform
## A rectangle you can stand on. Drag it around in the editor and change `size`.
## one_way = true means you can jump up through it from below (like floating ledges).
## The top-left corner is the node's position, so the walkable surface is at position.y.

@export var size := Vector2(400, 24):
	set(value):
		size = value
		_rebuild()
@export var one_way := true:
	set(value):
		one_way = value
		_rebuild()
@export var color := Color(0.45, 0.32, 0.2):
	set(value):
		color = value
		queue_redraw()
@export var grass_color := Color(0.36, 0.72, 0.32):
	set(value):
		grass_color = value
		queue_redraw()


func _ready() -> void:
	_rebuild()


func _rebuild() -> void:
	if not is_inside_tree():
		return
	# Layer 1 = solid ground, layer 2 = one-way platforms.
	collision_layer = 2 if one_way else 1
	collision_mask = 0
	var shape_node := get_node_or_null("Shape") as CollisionShape2D
	if shape_node == null:
		shape_node = CollisionShape2D.new()
		shape_node.name = "Shape"
		add_child(shape_node)
	var rect := RectangleShape2D.new()
	rect.size = size
	shape_node.shape = rect
	shape_node.position = size / 2.0
	shape_node.one_way_collision = one_way
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), color)
	draw_rect(Rect2(0, 0, size.x, minf(8.0, size.y)), grass_color)
