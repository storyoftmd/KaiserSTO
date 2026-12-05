@tool
extends StaticBody2D
class_name Platform
## A grassy block you can stand on. Drag it around in the editor and change `size`.
## one_way = true means you can jump up through it from below (like floating ledges).
## The top-left corner is the node's position, so the walkable surface is at position.y.

const GRASS := preload("res://art/tile_grass_top.png")
const DIRT := preload("res://art/tile_dirt.png")
const GRASS_SURFACE_ROW := 10  # row of tile_grass_top.png that lines up with the surface

@export var size := Vector2(400, 24):
	set(value):
		size = value
		_rebuild()
@export var one_way := true:
	set(value):
		one_way = value
		_rebuild()
## Turn off for cliffs and walls that shouldn't have grass on top.
@export var grassy := true:
	set(value):
		grassy = value
		queue_redraw()
@export var tint := Color.WHITE:
	set(value):
		tint = value
		queue_redraw()


func _ready() -> void:
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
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
	var dirt_top := 6.0 if grassy else 0.0
	draw_texture_rect(DIRT, Rect2(0, dirt_top, size.x, size.y - dirt_top), true, tint)
	# darker underside so floating ledges read as thick
	if one_way:
		draw_rect(Rect2(0, size.y - 4, size.x, 4), Color(0.3, 0.18, 0.1, 0.55))
	if grassy:
		var h := GRASS.get_height()
		draw_texture_rect(GRASS, Rect2(-4, -GRASS_SURFACE_ROW, size.x + 8, h), true, tint)
