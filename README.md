# Tower Defense Game

This is the official repository for the Tower Defense game, a strategy game where players defend their territories using strategically placed defenses to combat waves of enemies. 
The game is developed in Python and utilizes AI-generated images for all visual assets.

## Getting Started

### Prerequisites

- Python 3.x
- Pygame library
- pygame_gui library

### Installation

Clone the repo and install dependencies:

```bash
git clone https://github.com/benmega/tower-defense.git
cd tower-defense
pip install pygame-ce pygame_gui
```

The repo has no `requirements.txt`. The code imports `pygame` and `pygame_gui`; pygame_gui is built for pygame-ce (the pygame Community Edition), which provides the same `pygame` module.

### Running the Game

To start the game, run this from the repository root (images, sounds, level data and save files are all loaded through paths relative to the working directory):

```bash
python src/main.py
```

The game opens a 1067x800 window on the main menu.

## How to Play

- **Main menu:** Start Game opens the campaign map. Continue Game opens six save slots, with a toggle button to switch between loading and saving. Settings opens volume sliders and a Toggle Fullscreen button that is not implemented yet. Exit quits.
- **Campaign map:** Click an unlocked level marker to start that level. Move the mouse to a window edge to scroll the map. The Skills button opens the skills screen and the Main Menu button goes back. Only level 1 is unlocked at first; finishing a level unlocks the next one.
- **In a level:** Click a tower icon in the bar along the bottom to select it, then click a grass tile to build it for gold. Towers cannot be built on the enemy path, and they fire on their own at enemies in range. Enemies walk from the path's entrance to its exit, and each one that gets through costs you health. Waves start on a timer; click the next wave's button to start it early and earn bonus gold.
- **Winning and losing:** A level is complete when every wave has spawned and no enemies are left. It is lost when your health reaches zero. The end screen lets you go back to the map, replay the level or return to the main menu.

The game has:

- 15 tower types, with build costs in gold: Basic (100), Advanced (150), Sniper (200), Cannon (250), Flame (300), Frost (350), Electric (400), Laser (450), Missile (500), Poison (550), Splash (600), Multi (650), SpeedBoost (700), GoldBoost (750) and Debuff (800).
- 8 enemy types: Basic, Fast, Flying, Healer, Siege, Stealth, Swarm and Tank.
- 40 levels defined in `src/config/levels/LevelsAll.json`. The campaign map currently has markers for the first 30.

## Configuration

Settings are constants in [`src/config/config.py`](src/config/config.py). There are no environment variables or command-line options, so edit the file and restart the game. The main ones:

- `SCREEN_WIDTH`, `SCREEN_HEIGHT`, `FPS` and `DEFAULT_GRID_SIZE` (the board is 24x16 tiles)
- `PLAYER_HEALTH` and `PLAYER_GOLD`, the health and gold the player starts each level with
- `ENEMY_GOLD_VALUE`, `ENEMY_SCORE_VALUE` and `ENEMY_DAMAGE_TO_PLAYER`. Each enemy's health and speed are set in its own class under `src/entities/enemies/`; `ENEMY_HEALTH` and `ENEMY_SPEED` are not used.
- `TOWER_TYPES` (cost and image per tower) and `PROJECTILE_TYPES` (speed, damage and effect per projectile)
- `LEVELS_JSON_PATH`, the level file the game loads
- `BACKGROUND_MUSIC_VOLUME` (0, so music is silent until the volume is raised) and `SOUND_EFFECTS_VOLUME`
- `DEBUG`, which turns on extra console output

Level data is described in [`src/README.md`](src/README.md).

## Project Layout

- `assets/`: images and sounds
- `src/`: the game code, with its own [README](src/README.md) describing each package
- `src/tests/`: the tests
- `meta.py`, `getClassNames.py` and `getClassDetails.py`: small developer scripts that print the project's directory or class structure. The game does not use them.

## Tests

The tests use `unittest`. From the repository root:

```bash
python -m unittest discover -s src/tests
```

Some test modules under `src/tests` are unfinished stubs that do not parse, so discovery cannot import them. They are listed in [`src/README.md`](src/README.md#tests).
