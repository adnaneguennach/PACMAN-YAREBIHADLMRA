"""Entry point of the game: ``python3 pac-man.py config.json``."""

import os
import sys

from src.game_engine import GameEngine


class Pacman:
    """Launcher of the game."""

    def main_loop(self) -> None:
        """Check the command line and run the game."""
        if len(sys.argv) == 1:
            sys.argv.append("config.json")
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
