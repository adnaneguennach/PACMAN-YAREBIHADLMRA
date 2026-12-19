import pygame
from src.config import ConfigParser
from src.states import (
    FPS,
    EndScreenState,
    GameState,
    LeaderboardState,
    MainMenuState,
    PauseState,
    PlayingState,
    TextScreenState,
)
import json
import os


class LeaderboardManager:
    def __init__(self, filepath="leaderboard.json", max_entries=10):
        self.filepath = filepath
        self.max_entries = max_entries
        self.entries = self.load()

    def load(self):
        if not os.path.exists(self.filepath):
            return []
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            return sorted(data, key=lambda x: x["score"], reverse=True)[
                : self.max_entries
            ]
        except (OSError, json.JSONDecodeError, KeyError, TypeError):
            return []

    def add_score(self, name, score):
        clean_name = (name or "").strip()[:10] or "PLAYER"
        for element in self.entries:
            if clean_name == element["name"]:
                element["score"] = max(score, element["score"])
            else:
                self.entries.append({"name": clean_name, "score": int(score)})

        if len(self.entries) == 0:
            self.entries.append({"name": clean_name, "score": int(score)})
        sorted(self.entries, key=lambda x: x["score"], reverse=True)
        self.entries = self.entries[: self.max_entries]

        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(self.entries, f, indent=2)


class GameEngine:
    def __init__(self, config_path):

        config_obj = ConfigParser(config_path)
        self.config = config_obj.parsing_data()
        self.config_adapter()
        self.files_is_exist()

        pygame.init()
        self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        self.leaderboard = LeaderboardManager(self.highscore_filename)

        self.score = 0
        self.level_rank = 0
        self.running = True
        self.clock = pygame.time.Clock()

        self.states = {
            GameState.MAIN_MENU: MainMenuState(self),
            GameState.CREDITS: TextScreenState(
                self,
                "CREDITS",
                ["Created by Adnane and Achraf", "Engine: Python & Pygame"],
            ),
            GameState.INSTRUCTIONS: TextScreenState(
                self,
                "INSTRUCTIONS",
                [
                    "Move: Arrows or WASD",
                    "Eat all pacgums and super pacgums",
                    "Power-up lets you eat ghosts",
                    "P: Pause | ESC: Menu",
                ],
            ),
            GameState.CHEAT_MODE: TextScreenState(
                self,
                "CHEAT MODE",
                [
                    "I: Invincible",
                    "K: Speed +1",
                    "L: Speed -1",
                    "N: Next level"
                ],
            ),
            GameState.PLAYING: PlayingState(self),
            GameState.PAUSE: PauseState(self),
            GameState.GAME_OVER: EndScreenState(self, "GAME OVER", "red"),
            GameState.VICTORY: EndScreenState(self, "VICTORY!", "green"),
            GameState.LEADERBOARD: LeaderboardState(self),
        }
        self.state = GameState.MAIN_MENU

    def files_is_exist(self):
        assets = (
            "assets/ghost_images/blue.png",
            "assets/ghost_images/dead.png",
            "assets/ghost_images/ghost_return.png",
            "assets/ghost_images/orange.png",
            "assets/ghost_images/pink.png",
            "assets/ghost_images/powerup.png",
            "assets/ghost_images/red.png",
            "assets/pacgum/pacgum.png",
            "assets/pacgum/super_pacgum.png",
            "assets/player_images/right1.png",
            "assets/player_images/right2.png",
            "assets/player_images/right3.png",
            "assets/player_images/right4.png",
            "assets/player_images/left1.png",
            "assets/player_images/left2.png",
            "assets/player_images/left3.png",
            "assets/player_images/left4.png",
            "assets/player_images/bottom1.png",
            "assets/player_images/bottom2.png",
            "assets/player_images/bottom3.png",
            "assets/player_images/bottom4.png",
            "assets/player_images/top1.png",
            "assets/player_images/top2.png",
            "assets/player_images/top3.png",
            "assets/player_images/top4.png",
        )
        for image in assets:
            try:
                with open(
                    image,
                ) as _:
                    pass
            except (FileNotFoundError, PermissionError, Exception):
                print(f"Error: '{image}' not exist or access denied")
                exit()

    def config_adapter(self):
        self.highscore_filename = self.config.get(
            "highscore_filename", "leaderboard.json"
        )
        self.seed = self.config.get("seed", 42)
        self.points_per_pacgum = self.config.get("points_per_pacgum", 10)
        self.points_per_super_pacgum = self.config.get("points_per_super_pacgum", 50)
        self.points_per_ghost = self.config.get("points_per_ghost", 200)
        self.mount_lives = self.config.get("lives", 3)
        self.lives = self.config.get("lives", 3)
        self.player_speed = self.config.get("player_speed", 5)
        self.ghost_speed = self.config.get("ghost_speed", 4)
        self.levels = self.config.get("levels", [{"width": 10, "height": 10}])
        self.level_max_time = self.config.get("level_max_time", 120)

    def change_state(self, new_state: GameState):
        self.state = new_state
        self.states[self.state].on_enter()

    def reset_run(self):
        self.level_rank = 0
        self.lives = self.mount_lives
        self.score = 0
        self.states[GameState.PLAYING].init_playing(self)

    def run(self):
        try:
            while self.running:
                deltatime = self.clock.tick(FPS) / 1000
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self.running = False
                        break
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        if self.state == GameState.MAIN_MENU:
                            self.running = False
                            break
                    self.states[self.state].handle_event(event)

                if not self.running:
                    break

                self.states[self.state].update(deltatime)
                self.states[self.state].draw(deltatime)
                pygame.display.flip()
            pygame.quit()
        except KeyboardInterrupt:
            pass
        except BaseException as e:
            print(e)
            exit()
