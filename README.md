# Little Star

An asset-free 2D platform game written in Python with Pygame. Explore four hand-built worlds, collect coins, bounce on roaming creatures, dodge turret shots, and defeat the spider boss in the final arena.

## Run

```bash
python -m pip install -r requirements.txt
python main.py
```

## Controls

- Move: **A / D** or **Left / Right**
- Jump: **Space**, **W**, or **Up**
- Restart the current world: **R**
- Quit: **Esc**
- Start / play again: **Enter**

All visuals are drawn at runtime; no image, sound, or font assets are required.

Music and sound effects are synthesized at startup, so no audio assets are required. Press **M** to mute or restore them.

The player has three health points. Hits cause brief knockback and invulnerability; falling returns the player to the last safe platform. The current level restarts with full health only after all three points are lost.

Jumping has a short 120 ms coyote-time window after leaving a platform, so a slightly late jump input still works.

The final level is a spider-boss arena. Jump on the spider to knock off its eight legs; the finish flag unlocks when the boss is defeated.

## Project structure

- `main.py` — application entry point
- `platformer/game.py` — game loop, states, input, HUD, and scene transitions
- `platformer/entities.py` — player, walkers, shooting turrets, projectiles, coins, and platforms
- `platformer/level.py` — level objects and goal flag
- `platformer/level_data.py` — immutable definitions for the four worlds
- `platformer/background.py` — sky, clouds, and parallax hills
- `platformer/audio.py` — synthesized background music and sound effects
- `platformer/config.py` — shared display and physics settings
