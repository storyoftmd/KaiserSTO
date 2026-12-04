# Skyrope Saga (working title)

A 2D side-scrolling action RPG starter built with **Godot 4** (free game engine).
Run around a map of platforms and ladders, fight roaming monsters with hotkey
attacks, watch the damage numbers fly, and earn EXP to level up.

All art right now is simple placeholder shapes drawn in code, so you can swap in
your own sprites later.

## How to play it (first time)

1. Download **Godot 4.5 or newer** (the normal version, not ".NET") from
   https://godotengine.org/download. It's a single program; no installer needed.
   On Windows, unzip it and double-click `Godot_v4.x-stable_win64.exe`.
2. Get this project onto your computer: on GitHub click the green **Code**
   button, then **Download ZIP**, and unzip it (or clone it with GitHub Desktop).
3. In Godot's Project Manager click **Import**, pick the `project.godot` file in
   this folder, then click **Import & Edit**. The first open takes a few seconds.
4. Press **F5** (or the ▶ play button in the top right) to play.

## Controls

| Key | Action |
| --- | --- |
| Left / Right (or A / D) | Walk |
| Up / Down (or W / S) | Climb ladders |
| Alt or Space | Jump |
| Down + Jump | Drop through a floating platform |
| Ctrl or Z (hold) | Basic attack |
| Shift or X | **Arc Slash**: hits up to 4 monsters twice (8 MP) |
| C | **Mend**: heal 35% HP (15 MP) |

To change keys, edit `scripts/controls.gd`.

## What's in it

- **Player** (`scenes/player.tscn`, `scripts/player.gd`): walking, jumping,
  ladder climbing, dropping through platforms, attack + 2 skills, HP/MP with slow
  regen, knockback and blinking when hit, EXP and leveling (more HP, MP and attack
  each level), fainting and respawning.
- **Monsters** (`scenes/monsters/`): *Mossblob* (weak) and *Stumpling* (tougher).
  They wander, turn at edges, chase you briefly after you hit them, show an HP bar
  and floating damage numbers (red = critical hit), and respawn after a few seconds.
- **Test map** (`scenes/main.tscn`): ground, floating ledges, ladders, monster spawners.
- **HUD** (`scripts/hud.gd`): level, HP/MP/EXP bars, controls list, message log.

## Easy things to tweak

- **Move the map around:** open `scenes/main.tscn`, click a ledge under `Map`, and
  drag it, or change its `size` in the Inspector. Duplicate one with Ctrl+D.
- **Movement feel:** select `Player` in `main.tscn` and change `walk_speed`,
  `jump_velocity`, etc. in the Inspector.
- **Monster stats:** open a monster scene and change `max_hp`, `touch_damage`,
  `exp_reward`, `body_color`.
- **New monster:** right-click `scenes/monsters/mossblob.tscn` → *New Inherited
  Scene*, change its stats, save it, and point a spawner's `monster_scene` at it.
- **Spawn amounts:** click a spawner under `Spawners` and change `max_monsters`,
  `spawn_width` or `respawn_delay`.
