extends Label
class_name DamageNumber
## Floating text that rises and fades (damage, heals, "LEVEL UP!").


static func spawn(parent: Node, pos: Vector2, text_value: String, color: Color, font_size: int = 26) -> void:
	var n := DamageNumber.new()
	n.text = text_value
	var settings := LabelSettings.new()
	settings.font_size = font_size
	settings.font_color = color
	settings.outline_size = 6
	settings.outline_color = Color(0, 0, 0, 0.85)
	n.label_settings = settings
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	n.size = Vector2(240, font_size + 12)
	n.position = pos - Vector2(120, font_size)
	n.z_index = 100
	parent.add_child(n)
	var tween := n.create_tween()
	tween.set_parallel(true)
	tween.tween_property(n, "position:y", n.position.y - 45.0, 0.9) \
		.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tween.tween_property(n, "modulate:a", 0.0, 0.4).set_delay(0.5)
	tween.chain().tween_callback(n.queue_free)
