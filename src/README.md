# Source Code

Everything the game runs on is in this folder. How to install and start the game is in the [top-level README](../README.md); the short version is `python src/main.py` from the repository root.

## How it fits together

- `main.py` puts the repository root on `sys.path`, creates a `Game` (`game/game.py`) and calls `run()`.
- `Game.__init__` creates the managers, the board and the UI. `run()` then loops at `FPS`: process events, update, draw.
- `GameState` (`game/game_state.py`) names the screens the game can be on: `MAIN_MENU`, `OPTIONS`, `PLAYING`, `GAME_OVER`, `CAMPAIGN_MAP`, `LEVEL_COMPLETE`, `LOAD_GAME`, `SKILLS` and `LEVEL_DEFEAT`. `GameStateManager.change_state(state, screen)` runs the handler registered for that state (which opens that state's screen, starts its music, or does both) and then closes the screen passed in. `GAME_OVER` has no handler.
- `EventManager` passes each pygame event to pygame_gui and then to the handler for the current state. While playing, that handles clicks on the tower bar, tower placement and the wave buttons. In the other states it hands the event to the matching screen.
- Menus and screens are built with pygame_gui through `UIManager`, which subclasses `pygame_gui.UIManager` and is themed by `config/theme.json`.

A level runs like this. Clicking an unlocked marker on the campaign map calls `Game.initialize_game(index)`, which asks `LevelManager` to start that level and clears the towers. Each frame while playing:

1. `LevelManager.update_levels()` starts any wave whose time has come and returns newly spawned enemies, which go to `EnemyManager`.
2. `EnemyManager.update()` moves the enemies. A dead enemy gives the player its gold and score; one that reaches the end of the path damages the player.
3. `TowerManager.update()` lets each tower pick the first enemy in range and ask `ProjectileManager` for a projectile.
4. `CollisionManager` checks enemies against projectiles and calls `on_collision`, which applies damage and effects such as slow and poison.
5. When every wave has spawned and no enemies remain, the state changes to `LEVEL_COMPLETE`. When the player's health reaches 0, it changes to `LEVEL_DEFEAT`.

## Layout

| Path | Contents |
| --- | --- |
| `main.py` | Entry point. |
| `game/` | `game.py` (the `Game` class: main loop, save and load, enemy-defeated and damage callbacks), `game_state.py`, `level.py` (a path plus a list of waves, built from JSON), `player_info_panel.py` (gold, health, score and enemy-count labels). |
| `board/` | `game_board.py` (the 24x16 tile grid, drawing the grass, path, entrance and exit tiles, and the rule that towers go on grass only), `tower_selection_panel.py` (the tower bar at the bottom), `wave_panel.py` (the wave buttons). |
| `config/` | `config.py` (all settings), `theme.json` (pygame_gui theme), `levels/` (level data), `TestLevels V1.json` and `TestLevels V2.json` (smaller level sets in the same format; the game does not load them). |
| `entities/` | `Player.py`, `entity.py` (base sprite class), `enemies/`, `towers/`, `projectiles/`. See below. |
| `managers/` | `event_manager.py`, `game_state_manager.py`, `ui_manager.py`, `level_manager.py`, `enemy_manager.py`, `tower_manager.py`, `projectile_manager.py`, `collision_manager.py`, `audio_manager.py` and `entity_manager.py` (a base class holding a sprite group). |
| `screens/` | `screen.py` (base class with a background and a Return button), `main_menu.py`, `campain_map.py` (note the spelling; the campaign map and its scrolling camera), `level_completion.py` (the end-of-level overlay, for both completion and defeat), `skills_screen.py`, `options_screen.py`, `game_data_screen.py` (save and load slots). |
| `effects/` | `damage_effects.py`: `AoeDamageEffect`, an area-of-effect sprite that `FlameTower` creates but does not yet draw. |
| `utils/` | `helpers.py` (`load_scaled_image`, which most screens and entities use to load images) and `pathfinding.py`. |
| `save_data/` | `savegame_slot1.json` to `savegame_slot6.json`. |
| `tests/` | The unit tests. |

### Entities

- `enemies/`: `enemy.py` is the base class (path following, slow and poison effects). Eight subclasses set health and speed: `BasicEnemy`, `FastEnemy`, `FlyingEnemy`, `HealerEnemy`, `SiegeEnemy`, `StealthEnemy`, `SwarmEnemy` and `TankEnemy`. `enemy_wave.py` holds `EnemyWave`, which spawns `count` enemies of one type, one every `spawn_interval` milliseconds.
- `towers/`: `tower.py` is the base class. `tower_types.py` has one subclass per entry of `TOWER_TYPES`, and `TowerManager.tower_types` maps each name to its class.
- `projectiles/`: `projectile.py` moves a projectile towards its target. Its speed, damage and effect come from `PROJECTILE_TYPES` in `config/config.py`.

## Level data

The game loads `config/levels/LevelsAll.json` (set by `LEVELS_JSON_PATH` in `config/config.py`). It is a `levels` list; a level is picked by its position in the list. This is level 1, shortened:

```json
{
  "levels": [
    {
      "level_number": 1,
      "path": [{"x": 0, "y": 0}, {"x": 100, "y": 0}, {"x": 100, "y": 300}, {"x": 500, "y": 300}],
      "enemy_waves": [
        {"enemy_type": "BasicEnemy", "count": 2, "spawn_interval": 2000}
      ]
    }
  ]
}
```

- `path` lists the turning points in pixels. The first point is the entrance, where enemies appear, and the last is the exit. The board only draws straight horizontal or vertical runs between points, so consecutive points should share an `x` or a `y`.
- `enemy_type` is one of the eight class names above; an unknown name falls back to `BasicEnemy`. `spawn_interval` is in milliseconds.
- The first wave starts 5 seconds after the level starts, and each later wave 10 seconds after the one before (`Level.wave_initial_delay` and `Level.wave_subsequent_delay`). The player can start the next wave early.
- The other files in `config/levels/` (`Levels1-10.json`, `Levels11-19.json`, `Levels20-30.json`, `Levels31-40.json`) hold the same levels split by number range. The game does not read them, and they differ from `LevelsAll.json` for levels 1, 18 and 20, so edit `LevelsAll.json`.
- `LevelsAll.json` has 40 levels, but the campaign map (`screens/campain_map.py`) has 30 level markers.

## Save data

Each slot file is a JSON object with a `player` entry holding `gold`, `health`, `totalScore`, `levelScores`, `unlocked_levels` and `skills`. `Game.save_game` and `Game.load_game` read and write these through the save-slot screen (Continue Game on the main menu). The paths are relative to the working directory, and the six slot files are tracked in git, so saving in the game changes tracked files.

## Skills

`all_skills` in `screens/skills_screen.py` defines 12 skills with a maximum level, a point cost per level and prerequisites. In the code, a few of them take effect from the player's saved skill levels:

- `additional_gold` and `additional_health` raise starting gold and health by 100 per level (`Player.start_level`).
- `damage_boost` raises tower damage by 5% per level, `attack_speed` is added every frame to each tower's `attack_speed`, the frames between shots, so it slows towers down, and `tower_build_discount` takes 10 gold per level off a build (`TowerManager`).

The other skills are listed on the skills screen but nothing reads them yet.

## Tests

The tests use `unittest`. From the repository root:

```bash
python -m unittest discover -s src/tests
```

They are grouped by area: `test_board/`, `test_entities/` (`enemies/`, `projectiles/`, `towers/`), `test_game_logic/`, `test_utils/`, `utils/` and `integration_tests/`.

These files contain only commented-out TODO bodies and do not parse, so they cannot be imported: `integration_tests/test_game_flow.py`, `test_board/test_board_layout.py`, `test_board/test_game_board.py`, `test_game_logic/test_level.py` and `test_game_logic/test_tower_manager.py`. `conftest.py` is also a copy of a pathfinding test stub that does not parse.

## Placeholders and unused code

Some modules are stubs or are not wired into the game:

- `utils/pathfinding.py` has a grid `find_path` that the game does not call; enemies follow the fixed path from the level data. `utils/collision.py` is not imported anywhere, and `utils/constants.py`, `utils/math_utils.py` and `utils/rendering.py` are empty.
- In `managers/`, `ai_manager.py` and `input_manager.py` are fully commented out, `animation_manager.py` holds only a docstring, and `asset_manager.py`, `scene_manager.py` and `screen_manager.py` are not used by the game.
- `entities/gems/`, `entities/power_ups/`, `entities/obstacles/`, `entities/projectiles/bullet.py` and `entities/projectiles/missile.py` are not imported by the game. `entities/movable_entity.py` and `entities/projectiles/projectile_types.py` are empty.
- Towers have `upgrade_level`, `upgrade_effects` and `sell_value` attributes, and `TowerManager` has `upgrade_tower` and `remove_tower`, but `Tower` has no `upgrade` method and no screen calls these, so towers cannot be upgraded or sold in the game.
- The Skills screen creates its buttons but never adds them to `SkillsScreen.skill_buttons`, so pressing a skill button does nothing.
- `OptionsScreen` calls `AudioManager.set_sfx_volume`, which does not exist, so moving the effects-volume slider raises an error. The Toggle Fullscreen button only prints a message.
