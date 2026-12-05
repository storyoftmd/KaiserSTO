extends Node
## Sets up the keyboard controls when the game starts.
## Want different keys? Change them in BINDINGS below.

const BINDINGS := {
	"move_left": [KEY_LEFT, KEY_A],
	"move_right": [KEY_RIGHT, KEY_D],
	"move_up": [KEY_UP, KEY_W],
	"move_down": [KEY_DOWN, KEY_S],
	"jump": [KEY_ALT, KEY_SPACE],
	"attack": [KEY_CTRL, KEY_Z],
	"skill_1": [KEY_SHIFT, KEY_X],  # Arc Slash
	"skill_2": [KEY_C],  # Mend
}


func _ready() -> void:
	for action: String in BINDINGS:
		if not InputMap.has_action(action):
			InputMap.add_action(action)
		for key: int in BINDINGS[action]:
			var event := InputEventKey.new()
			event.physical_keycode = key as Key
			InputMap.action_add_event(action, event)
