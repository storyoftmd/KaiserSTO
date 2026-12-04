extends Node2D
## Layered scrolling background. Farther layers move slower than the camera,
## which gives the scene depth. Lives on a CanvasLayer behind the world.

## Each layer: texture, horizontal speed (0 = fixed, 1 = moves with the world),
## vertical speed, and how far up from the screen bottom its bottom edge sits.
const LAYERS := [
	[preload("res://art/bg_clouds.png"), 0.05, 0.02, 380.0],
	[preload("res://art/bg_hills.png"), 0.15, 0.08, 40.0],
	[preload("res://art/bg_forest.png"), 0.4, 0.25, -40.0],
]
const SKY := preload("res://art/bg_sky.png")
const GROUND_CAMERA_Y := 560.0  # camera height when you stand on the ground

var _cam := Vector2.ZERO


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_2d()
	if camera:
		_cam = camera.get_screen_center_position()
	queue_redraw()


func _draw() -> void:
	var view := get_viewport_rect().size
	draw_texture_rect(SKY, Rect2(Vector2.ZERO, view), false)
	for layer: Array in LAYERS:
		var tex: Texture2D = layer[0]
		var w := float(tex.get_width())
		var h := float(tex.get_height())
		var x := -fposmod(_cam.x * float(layer[1]), w)
		var y := view.y - float(layer[3]) - h + (GROUND_CAMERA_Y - _cam.y) * float(layer[2])
		while x < view.x:
			draw_texture(tex, Vector2(x, y))
			x += w
