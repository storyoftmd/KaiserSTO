@tool
extends Node2D
class_name BlobVisual
## Placeholder drawing for monsters: a bouncy blob with eyes.
## Feet at (0, 0), facing right (the monster flips it).

@export var color := Color(0.4, 0.75, 0.35):
	set(value):
		color = value
		queue_redraw()
@export var size := Vector2(38, 30):
	set(value):
		size = value
		queue_redraw()

var flash := 0.0:
	set(value):
		flash = value
		queue_redraw()
var _t := randf() * 10.0


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	var w := size.x
	var h := size.y + sin(_t * 6.0) * 1.5
	var c := color.lerp(Color.WHITE, flash)
	var r := w * 0.5
	draw_circle(Vector2(0, -h + r), r, c)
	draw_rect(Rect2(-r, -h + r, w, maxf(h - r, 0.0)), c)
	draw_rect(Rect2(-r, -4, w, 4), c.darkened(0.25))
	for x: float in [w * 0.12, w * 0.32]:
		var eye := Vector2(x, -h * 0.62)
		draw_circle(eye, 4.0, Color.WHITE)
		draw_circle(eye + Vector2(1.2, 0.5), 2.2, Color.BLACK)
