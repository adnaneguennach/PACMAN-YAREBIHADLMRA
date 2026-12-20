# Where we got stuck

- **Ghosts.** This took the longest. Chasing, running away and the dead mode needed many commits (11 to 19 Nov), and collisions were wrong for a while.
- **Pixels and cells.** The conversion had to be rewritten once the maze was centred on the screen, because the player, the ghosts and the drawing all depend on it.
- **Code we didn't understand.** At one point part of the code had been generated without us really understanding it. We removed it (commit "remove vibe coded parts") and rewrote it ourselves, because we have to explain everything in the defense.
- **Config errors.** Our first config code stopped the game on any problem. The subject wants safe defaults and no crash, so we reworked it at the end.
- **Typing.** mypy would not even start until we added `src/__init__.py`, and the classes that import each other needed `TYPE_CHECKING` imports.
- **Screen size.** With 40 pixel cells the biggest level only fits on a large screen. We accepted this limit.
