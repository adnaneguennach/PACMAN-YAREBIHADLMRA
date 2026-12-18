# Who did what

There are two of us. We split the project in two halves: Adnane did the rendering, Achraf did the logic.

## Adnane: rendering

- Project setup and folder structure
- Drawing the maze and centring it on the screen (offsets)
- Drawing pacgums and super-pacgums
- The drawing loop and the HUD
- The screens and menus (state classes) and the leaderboard screen
- The first version of the Makefile

## Achraf: logic

- Reading and validating the config file (pydantic models)
- Player movement and collisions with walls
- Ghost behaviour: wandering, chasing with BFS, running away, going back to the corner when eaten
- Lives, scoring, power-up timers, level timer, speeds from the config
- Cheat keys
- Error handling and cleaning the code

## How we worked

We each had our own part and merged on git. When one part depended on the other (for example the pixel/cell conversion, which the player, the ghosts and the drawing all use) we agreed on the function names first and then coded our side. At the end we reviewed the whole project against the subject together and added type hints, docstrings, lint fixes, packaging and these documents (with some help from Claude Code, see the README).
