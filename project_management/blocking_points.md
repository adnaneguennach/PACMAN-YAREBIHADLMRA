# Blocking points

- **Ghost movement:** several commits (2026-11-11 → 11-19) were needed to get chase, flee and dead movement working and to fix collisions.
- **Pixel/cell coordinates:** the cell/pixel conversion had to be redone (2026-11-02 and 11-07) once the maze was centred on the screen.
- **Code ownership:** part of the code was rewritten (`remove vibe coded parts`, 2026-11-22) so that every member can explain what they submit.
- **Typing:** mypy could not run until `src/__init__.py` existed, and the engine/state classes referencing each other needed `TYPE_CHECKING` imports to avoid circular imports.
- **Screen size:** the fixed 40 px cell size needs a large screen for the biggest levels (known limitation).
