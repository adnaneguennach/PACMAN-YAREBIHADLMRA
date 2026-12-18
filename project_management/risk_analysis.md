# Risks

| Risk | What we did about it |
|------|----------------------|
| The config file is wrong or missing (it is changed during the defense) | Every key is checked on its own. A bad value gets a warning and a default, and the game keeps running. |
| The highscore file is broken or can't be written | Bad entries are dropped, write errors are printed, the game never crashes. |
| An image is missing | All images are checked when the game starts, with a clear message. |
| The maze generator fails | The error is printed and the game stops without a traceback. |
| The biggest level doesn't fit the screen | Known limit. The cells are 40 pixels, so the last level needs a big screen. We tested on a big screen only. |
| One of us can't explain the other's code | We reviewed each other's modules before the defense. |
| The packaged game doesn't work on another OS | We built it on macOS only. It has to be rebuilt on each OS. |
