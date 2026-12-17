# Team organisation

README logins: ael-bala, aguennac. Git authors: `adnaneguennach` (Adnane) and `achraf` / `achraf5201` (Achraf).

## Who did what (from the git history)

| Member | Main work |
|--------|-----------|
| Adnane | Project setup and structure, maze drawing and offsets, rendering, pacgums and super-pacgums, drawing loop, state machine, leaderboard, first Makefile |
| Achraf | Config parsing and pydantic models, player movement, ghost behaviours (wander, chase, flee, dead), `tools.py`, lives, cheat keys, error handling, level timer, speeds, code cleaning |

Final lint, type hints, docstrings, Makefile and packaging work were done with the help of Claude Code (see the README).

## How we worked

- Work was split by module (rendering/states vs. player/ghosts/config) and merged through git (`merge my branch to main branch`, 2026-11-19).
- Shared interfaces (cell/pixel conversion, `Maze` API, state classes) were decided together before coding dependent modules.
- A review against the subject was done on 2026-12-17.

*Edit this file if the real split of work differs.*
