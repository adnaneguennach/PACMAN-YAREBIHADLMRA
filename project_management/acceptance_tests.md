# Acceptance test plan

Tests were run with scripts in headless mode (`SDL_VIDEODRIVER=dummy`) and by playing.

| Feature | Test | Result |
|---------|------|--------|
| Mazes | 9 sizes x 5 seeds: wall symmetry, correct size, every pacgum and corner reachable | Pass |
| BFS | Same cell, adjacent cell, unreachable goal | Pass |
| Gameplay | Life loss and respawn, edible ghost (+200), power duration, ghost respawn, level win, victory, game over and name entry, pause keeps the score | Pass |
| Config speeds | `player_speed` and `ghost_speed` are applied in game | Pass |
| Empty `levels` | Falls back to a 10x10 level | Pass |
| Command line | No argument and two arguments print a usage message | Pass |
| Lint | `make lint` and `make lint-strict` (flake8 + mypy) | Pass |
| Packaging | `pyinstaller pacman.spec` builds and the packaged game starts | Pass (macOS) |
| Config errors | Unknown key, `lives=0`, wrong types, `levels` not a list, top-level array | Fail: the game prints a message and exits instead of using defaults |
| Config comments | `#` comment lines | Fail: not supported |
| Highscore names | Max 10 characters, letters, digits and spaces | Fail: 12 printable characters are accepted |
| Highscore file | Unwritable path | Fail: crashes |

## Bugs found and fixed

- Maze, ghost and player code had no type hints or docstrings, and flake8 reported 25 errors.
- `src/__init__.py` was missing, so mypy could not run.
- The Makefile only had a `run` rule, and it pointed to a module that no longer existed.
- No packaging spec.

## Known issues

- The config and highscore failures listed above.
- The HUD shows the elapsed time, not the remaining time.
- Cheat keys are always active; ghost freeze and extra lives are not implemented.
- Several ghosts touching the player in the same frame can remove more than one life.
- Cheat state (invincibility, speed) is lost when the player dies.
- The pause screen is one line of text, not a menu; the victory screen has no congratulatory message.
