extends Control
## The on-screen display: level, HP/MP/EXP bars, controls, and a message log.

var player: Player
var _messages: Array = []


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	player = get_tree().get_first_node_in_group("player") as Player
	if player:
		player.message.connect(_on_message)


func _on_message(text: String) -> void:
	_messages.append({"text": text, "time": 5.0})
	if _messages.size() > 6:
		_messages.pop_front()


func _process(delta: float) -> void:
	for m in _messages:
		m.time -= delta
	_messages = _messages.filter(func(m: Dictionary) -> bool: return m.time > 0.0)
	queue_redraw()


func _draw() -> void:
	if player == null:
		return
	var font := ThemeDB.fallback_font
	var vp := size
	var panel_h := 64.0
	draw_rect(Rect2(0, vp.y - panel_h, vp.x, panel_h), Color(0.08, 0.08, 0.12, 0.88))
	_text(font, Vector2(16, vp.y - 32), "Lv. %d" % player.level, 26, Color(1.0, 0.85, 0.3))
	_bar(Rect2(110, vp.y - 56, 260, 20), float(player.hp) / player.max_hp,
		Color(0.85, 0.2, 0.25), "HP  %d / %d" % [player.hp, player.max_hp])
	_bar(Rect2(390, vp.y - 56, 260, 20), float(player.mp) / player.max_mp,
		Color(0.2, 0.45, 0.95), "MP  %d / %d" % [player.mp, player.max_mp])
	var need := player.exp_to_next_level()
	var ratio := float(player.experience) / need
	_bar(Rect2(110, vp.y - 28, vp.x - 126, 16), ratio, Color(0.95, 0.8, 0.2),
		"EXP  %d / %d  (%.1f%%)" % [player.experience, need, ratio * 100.0])

	var hints := [
		"Arrows / WASD: move, Up/Down: climb",
		"Alt / Space: jump   (Down + jump: drop)",
		"Ctrl / Z: attack (hold to repeat)",
		"Shift / X: Arc Slash  (%d MP)" % Player.ARC_SLASH_MP,
		"C: Mend  (%d MP)" % Player.MEND_MP,
	]
	draw_rect(Rect2(vp.x - 350, 8, 340, 18 + hints.size() * 20), Color(0, 0, 0, 0.45))
	for i in hints.size():
		_text(font, Vector2(vp.x - 340, 30 + i * 20), hints[i], 15, Color(1, 1, 1, 0.92))

	for i in _messages.size():
		var m: Dictionary = _messages[i]
		var y := vp.y - panel_h - 14.0 - (_messages.size() - 1 - i) * 22.0
		_text(font, Vector2(16, y), m.text, 17, Color(1, 1, 1, clampf(m.time, 0.0, 1.0)))


func _bar(rect: Rect2, ratio: float, color: Color, label: String) -> void:
	draw_rect(rect, Color(0, 0, 0, 0.6))
	draw_rect(Rect2(rect.position, Vector2(rect.size.x * clampf(ratio, 0.0, 1.0), rect.size.y)), color)
	draw_rect(rect, Color(1, 1, 1, 0.5), false, 1.0)
	_text(ThemeDB.fallback_font, rect.position + Vector2(6, rect.size.y - 4), label, int(rect.size.y * 0.75), Color.WHITE)


func _text(font: Font, pos: Vector2, text: String, font_size: int, color: Color) -> void:
	draw_string_outline(font, pos, text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, 4, Color(0, 0, 0, color.a * 0.8))
	draw_string(font, pos, text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, color)
