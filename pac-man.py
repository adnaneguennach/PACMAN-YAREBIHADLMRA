"""Entry point of the Pac-Man game.

Usage:
    python3 pac-man.py config.json
"""

import sys

from src.game_engine import GameEngine


class Pacman:
    """Command-line launcher of the game."""

    def main_loop(self) -> None:
        """Check the arguments, then create and run the game engine.

        The program exits with a message if the configuration file is not
        provided or if the game raises an unexpected error.
        """
        if len(sys.argv) != 2:
            try:
                raise ValueError("Error: config file not provided\n"
                                 "python3 pac-man.py config.json")
            except ValueError as e:
                print(e)
                exit()
        try:
            GameEngine(sys.argv[1]).run()
        except BaseException as e:
            print(e)
            exit()


if __name__ == "__main__":
    Pacman().main_loop()
