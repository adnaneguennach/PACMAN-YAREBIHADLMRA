import sys

from src.game_engine import GameEngine


class Pacman:
    def main_loop(self):
        if len(sys.argv) < 2:
            try:
                raise ValueError("Error: config file not provided")
            except ValueError as e:
                print(e)
                exit()

        GameEngine(sys.argv[1]).run()


if __name__ == "__main__":
    Pacman().main_loop()
