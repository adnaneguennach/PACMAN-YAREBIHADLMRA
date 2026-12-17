import sys

from src.game_engine import GameEngine


class Pacman:
    def main_loop(self):
        if len(sys.argv) != 2:
            try:
                raise ValueError("Error: config file not provided\n" \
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
