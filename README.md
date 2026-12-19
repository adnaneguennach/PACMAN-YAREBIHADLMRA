*This project has been created as part of the 42 curriculum by ael-bala, aguennac.*

# Pac-Man: Ghosts! More ghosts!

## Description

A Pac-Man game written in Python with `pygame`. You eat all the pacgums of a maze while four ghosts chase you. Eat a super-pacgum and the ghosts become edible for a few seconds. Clear a level to go to the next one. There are 10 levels, a timer per level, 3 lives and a top 10 highscore table.

The mazes are made by the A-Maze-ing package we were assigned (we did not write a generator).

## Instructions

You need Python 3.10+ and [uv](https://docs.astral.sh/uv/).

```bash
make install                      # install dependencies
make run                          # run with config.json
python3 pac-man.py config.json    # same thing, by hand
```

The program takes exactly one argument: a JSON config file.

Other Makefile rules: `make debug` (runs under pdb), `make clean` (removes caches), `make lint` (flake8 + mypy), `make package` (builds the game with PyInstaller in `dist/pacman/`).

### Controls

| Action | Keys |
|--------|------|
| Move | Arrow keys or WASD |
| Menus | Up/Down, then Enter or Space |
| Pause / resume | `P` |
| Back to menu | `Esc` (or `M` in the pause screen) |

Cheat keys, used while playing: `I` invincible on/off, `N` skip the level, `K` faster, `L` slower.

## Configuration

`config.json` is a JSON file. Lines that start with `#` or `//` are comments. If something is wrong (missing file, bad value, unknown key) the game prints a message, uses the default for that value and keeps going.

| Key | Default | Meaning |
|-----|---------|---------|
| `highscore_filename` | `highscores.json` | where scores are saved (must end in `.json`) |
| `lives` | `3` | starting lives |
| `points_per_pacgum` | `10` | score for a pacgum |
| `points_per_super_pacgum` | `50` | score for a super-pacgum |
| `points_per_ghost` | `200` | score for an eaten ghost |
| `player_speed` | `4` | player speed (cells per second) |
| `ghost_speed` | `3` | ghost speed (ghosts move at half of it) |
| `seed` | `42` | seed of the first maze |
| `level_max_time` | `120` | seconds per level (minimum 10); when it reaches zero the game is over |
| `levels` | one 10x10 level | list of `{"width": .., "height": ..}`, each side at least 5 |

The `config.json` in the repo has 10 levels. The biggest ones need a large screen (the last one is about 1880x1000 pixels).

## Highscore

Scores are saved in a JSON file when the player enters a name at the end of a game (win or lose). Only the top 10 are kept. Names are at most 10 characters, letters, digits and spaces only. Scores are never negative. If the file is missing or broken, the game starts with an empty table and never crashes. We chose a plain JSON file because it is simple, easy to read and easy to delete to reset.

## Maze Generation

We use the `mazegenerator` package (`mazegenerator-2.1.0-py3-none-any.whl`) without modifying it. In `src/playing.py` we call `MazeGenerator(size=(w, h), perfect=False, seed=...)` and read its `.maze` grid. `perfect=False` gives loops, which is what Pac-Man needs. Level 1 uses the `seed` from the config, the next levels are random. Each cell is a number where the bits mean a wall: 1 north, 2 east, 4 south, 8 west.

## Implementation

- **Player:** moves cell by cell, remembers the next direction you pressed, goes back to the centre when it loses a life.
- **Ghosts:** they wander randomly. When the player gets close they chase using BFS (shortest path). When the player is powered up they run away. An eaten ghost goes back to its corner and comes back after 6 seconds.
- **Power-up:** lasts 6 seconds.
- **Rendering:** `pygame`, fullscreen, cells of 40 pixels, 60 FPS. The HUD shows score, lives, level and remaining time.
- **States:** each screen is a small class: the menus, pause, game over, victory and leaderboard are in `src/screens.py`, the game itself is in `src/playing.py`.
- **Code quality:** flake8 clean, type hints checked by mypy, docstrings everywhere.

## General Software Architecture

```
pac-man.py          entry point
config.json         example configuration
Makefile, pacman.spec   build, lint and packaging
project_management/ planning documents
src/
  config.py         reads and checks the config file
  models.py         pydantic models for the config
  game_engine.py    main loop, highscores
  states.py         list of screens and their base class
  screens.py        menu, text pages, leaderboard, pause, game end
  playing.py        the game: level, keys, collisions, timer
  drawing.py        helpers to write text
  sprites.py        loads each image once
  maze.py           maze grid, pellets, drawing, HUD
  player.py         the player
  ghost.py          the ghosts
  tools.py          BFS and ghost detection zone
```

`pac-man.py` creates a `GameEngine`. The engine owns one object per state. The playing state owns the maze, the player and the 4 ghosts.

## Project Management

See [project_management/](./project_management/) for our timeline, who did what, risks, tests and problems.

## Resources

- Pac-Man: https://en.wikipedia.org/wiki/Pac-Man
- Python: https://docs.python.org/3/
- pygame: https://www.pygame.org/docs/
- pydantic: https://docs.pydantic.dev/
- Breadth-first search: https://en.wikipedia.org/wiki/Breadth-first_search
- flake8: https://flake8.pycqa.org/ and mypy: https://mypy.readthedocs.io/
- PyInstaller: https://pyinstaller.org/

### Use of AI

We used Claude Code at the end of the project to add type hints and docstrings, fix flake8 and mypy errors, make the config and highscore code more robust, write the Makefile and packaging spec, and help write these documents. We ran the tests it wrote, and we read and understand the code it added (it is marked with `# --- ADDED ---` comments).
