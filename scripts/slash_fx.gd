extends Node2D
class_name SlashFx
## A quick arc that shows where an attack swings.

var radius := 30.0
var color := Color.WHITE
var progress := 0.0:
	set(value):
		progress = value
		queue_redraw()


static func spawn(parent: Node, pos: Vector2, arc_radius: float, facing: int, arc_color: Color) -> void:
	var fx := SlashFx.new()
	fx.position = pos
	fx.radius = arc_radius
	fx.color = arc_color
	fx.scale.x = facing
	fx.z_index = 50
	parent.add_child(fx)
	var tween := fx.create_tween()
	tween.tween_property(fx, "progress", 1.0, 0.18)
	tween.tween_callback(fx.queue_free)


func _draw() -> void:
	var start := -PI * 0.6
	var end := lerpf(start + 0.05, PI * 0.45, progress)
	var c := color
	c.a *= 1.0 - progress * 0.6
	draw_arc(Vector2.ZERO, radius, start, end, 24, c, maxf(radius * 0.12, 4.0))
