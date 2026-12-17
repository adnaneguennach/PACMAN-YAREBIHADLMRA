# Timeline

No Gantt chart was kept during the project. The phases below are rebuilt from the git history (first commit 2026-10-29, last commits 2026-12-17).

| Period | Phase | Result |
|--------|-------|--------|
| 2026-10-29 | Setup | Project structure, config file and pydantic models, drawing loop, Makefile, maze integration |
| 2026-11-02 → 11-09 | Core mechanics | Pixel/cell conversion, player movement, maze rendering, pacgums and super-pacgums |
| 2026-11-11 → 11-19 | Ghosts | Detection range, chase (BFS), flee, dead mode, `tools.py` |
| 2026-11-22 → 11-28 | Game rules | Lives, seed for level 1, power-up timers, cheat keys |
| 2026-12-05 → 12-10 | Interface | State machine (menus, pause, end screens), leaderboard, error handling |
| 2026-12-16 → 12-17 | Finishing | Level timer, configurable speeds, assets check, cleaning; then lint, type hints, docstrings, Makefile and packaging |

## Progress against the subject (2026-12-17)

| Subject item | Status |
|--------------|--------|
| Maze from the A-Maze-ing package | Done |
| Config file with `//` comments | Done; `#` comments, clamping to defaults and ignoring unknown keys are still to do |
| Highscores (top 10, persistent) | Done; name rules (10 characters, alphanumeric) still to do |
| Menus, HUD, game over, victory, pause | Done (pause and victory screens are basic) |
| Level time limit | Done |
| Cheat mode | Partial (invincibility, level skip, speed) |
| flake8, mypy, type hints, docstrings | Done |
| Makefile rules | Done |
| Packaging | PyInstaller spec and `make package` done; upload to Itch.io/Steam still to do |
| README | Still has TODO sections |
