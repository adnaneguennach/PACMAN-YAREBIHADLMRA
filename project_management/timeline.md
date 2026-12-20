# Timeline

We did not keep a Gantt chart while working, so this is rebuilt from our git history. It started on 2026-10-29 and the last commits are from 2026-12-18.

| When | What we did |
|------|-------------|
| 29 Oct | Set up the project, config file and models, first drawing loop, Makefile, plugged in the maze generator |
| 2 to 9 Nov | Pixel/cell conversion, player movement, drawing the maze, pacgums and super-pacgums |
| 11 to 19 Nov | The ghosts: detection range, chasing, running away, dead mode |
| 22 to 28 Nov | Lives, seed for level 1, power-up timers, cheat keys |
| 5 to 10 Dec | Menus and screens, leaderboard, error handling |
| 16 to 18 Dec | Level timer, speeds from the config, cleaning, then lint, type hints, docstrings, packaging and docs |

## Where we are against the subject

- Done: mazes from the A-Maze-ing package, config with comments and safe defaults, highscores, menus and HUD, level timer, flake8/mypy, Makefile, packaging spec.
- Basic only: the pause screen (one line of text) and the victory screen (no congratulation message).
- Partial: cheat mode (invincibility, skip level, speed; no ghost freeze or extra lives).
- Not done yet: uploading the build to Itch.io or Steam, which needs our own account.
