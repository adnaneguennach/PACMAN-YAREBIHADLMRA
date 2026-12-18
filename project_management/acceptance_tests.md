# Tests

We tested by running small scripts without a window (`SDL_VIDEODRIVER=dummy`) and by playing the game.

| What | How | Result |
|------|-----|--------|
| Mazes | 9 sizes with several seeds: walls match on both sides, every pacgum and corner can be reached | OK |
| Ghost pathfinding | same cell, next cell, unreachable cell | OK |
| Game rules | losing a life, eating a ghost (+200), power-up length, ghost coming back, clearing a level, victory, game over, entering a name, pause | OK |
| Config | missing file, broken JSON, `#` and `//` comments, unknown key, `lives=0`, `lives="a"`, `lives=2.5`, empty or bad `levels`, level too small, array instead of object, a folder instead of a file | OK: message and default, no crash |
| Highscores | missing or broken file, not a list, entries without a name, negative or text scores, long names with symbols, empty name, more than 10 scores, file that can't be written | OK |
| Command line | no argument, two arguments | usage message |
| Lint | flake8 and mypy | no errors |
| Packaging | PyInstaller build starts | OK on macOS |

## Bugs we found and fixed

- The speeds from the config were ignored (hard-coded values).
- An empty `levels` list crashed the game.
- Unknown keys and bad values in the config stopped the game, and `#` comments were not supported.
- Highscore names accepted 12 characters of anything, and a bad highscore file or an unwritable path could crash the game.
- The HUD showed elapsed time instead of remaining time.
- The Makefile only had a `run` rule.

## Still not good

- Cheat keys work all the time, not only in a "cheat mode".
- If two ghosts touch the player in the same frame, he can lose more than one life.
- Dying resets the player, so invincibility and speed changes are lost.
- The pause screen is just a line of text, and the victory screen has no message.
- Running out of time ends the game immediately.
