@tool
extends Node2D
class_name PlayerVisual
## Placeholder drawing for the hero. Swap this for a Sprite2D or
## AnimatedSprite2D with real art whenever you're ready.
## The feet are at (0, 0) and it faces right; the player flips it to face left.

@export var body_color := Color(0.25, 0.45, 0.85):
	set(value):
		body_color = value
		queue_redraw()
@export var skin_color := Color(1.0, 0.84, 0.7):
	set(value):
		skin_color = value
		queue_redraw()
@export var hair_color := Color(0.35, 0.2, 0.12):
	set(value):
		hair_color = value
		queue_redraw()

var climbing := false:
	set(value):
		climbing = value
		queue_redraw()
var swing := 0.0:
	set(value):
		swing = value
		queue_redraw()


func play_swing() -> void:
	swing = 0.01
	var tween := create_tween()
	tween.tween_property(self, "swing", 1.0, 0.15)
	tween.tween_interval(0.08)
	tween.tween_property(self, "swing", 0.0, 0.0)


func _draw() -> void:
	var dark := Color(0.18, 0.18, 0.26)
	draw_rect(Rect2(-9, -14, 7, 14), dark)
	draw_rect(Rect2(2, -14, 7, 14), dark)
	draw_rect(Rect2(-11, -34, 22, 21), body_color)
	draw_circle(Vector2(0, -42), 10.0, skin_color)
	draw_rect(Rect2(-11, -53, 22, 7), hair_color)
	if climbing:
		# Seen from behind: back of the head is all hair.
		draw_circle(Vector2(0, -43), 9.0, hair_color)
		return
	draw_circle(Vector2(5, -43), 2.0, Color.BLACK)
	var angle := -2.2
	if swing > 0.0:
		angle = lerpf(-2.2, 0.7, swing)
	var hand := Vector2(8, -24)
	var dir := Vector2.from_angle(angle)
	draw_line(hand - dir * 7.0, hand, Color(0.45, 0.28, 0.12), 5.0)
	draw_line(hand, hand + dir * 30.0, Color(0.86, 0.88, 0.95), 4.0)
