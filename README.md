# Little Star

An asset-free 2D platform game written in Python with Pygame. Explore four hand-built worlds, collect coins, bounce on roaming creatures, dodge turret shots, and defeat the spider boss in the final arena.

## Set up

Create and activate a virtual environment from the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux, activate it with:

```bash
source .venv/bin/activate
```

Install the game dependencies and start the game:

```bash
python -m pip install -r requirements.txt
python main.py
```

## Build a Windows executable

Build on Windows using Python 3.10 or newer, with the project virtual environment activated. The generated executable includes Python, Pygame, and the game, so Python does not need to be installed on the computer that runs it.

1. Open Command Prompt or PowerShell in the project folder.
2. Install the build dependencies:

   ```bash
   python -m pip install -r requirements-build.txt
   ```

3. Run the build script:

   ```bat
   build_exe.bat
   ```

The standalone file will be created at `dist\LittleStar.exe`. You can also build it directly with:

```bash
python -m PyInstaller --noconfirm --clean --onefile --windowed --name LittleStar main.py
```

Build the executable on Windows; PyInstaller does not cross-compile Windows executables from other operating systems.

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
