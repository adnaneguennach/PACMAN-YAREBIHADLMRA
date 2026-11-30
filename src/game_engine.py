import pygame
from src.config import ConfigParser
from src.states import (
    CELL_SIZE,
    FPS,
    EndScreenState,
    GameState,
    MainMenuState,
    PauseState,
    PlayingState,
    TextScreenState,
)


class GameEngine:
    def __init__(self, config_path):
        pygame.init()
        self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        config_obj = ConfigParser(config_path)
        self.config = config_obj.parsing_data()
        self.config_adapter()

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
                ["M: Invincible", "K: Speed +1", "L: Speed -1", "O: Next level"],
            ),
            GameState.PLAYING: PlayingState(self),
            GameState.PAUSE: PauseState(self),
            GameState.GAME_OVER: EndScreenState(self, "GAME OVER", "red"),
            GameState.VICTORY: EndScreenState(self, "VICTORY!", "green"),
        }
        self.state = GameState.MAIN_MENU

    def config_adapter(self):
        self.highscore_filename = self.config["highscore_filename"]
        self.seed = self.config["seed"]
        self.points_per_pacgum = self.config["points_per_pacgum"]
        self.points_per_super_pacgum = self.config["points_per_super_pacgum"]
        self.points_per_ghost = self.config["points_per_ghost"]
        self.mount_lives = self.config["lives"]
        self.lives = self.config["lives"]
        self.player_speed = self.config["player_speed"]
        self.ghost_speed = self.config["ghost_speed"]
        self.levels = self.config["levels"]

    def change_state(self, new_state: GameState):
        self.state = new_state
        self.states[self.state].on_enter()

    def reset_run(self):
        self.level_rank = 0
        self.lives = self.mount_lives
        self.score = 0
        self.states[GameState.PLAYING].init_playing(self)

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000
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

            self.states[self.state].update(dt)
            self.states[self.state].draw(dt)
            pygame.display.flip()

        pygame.quit()
