from enum import Enum
import pygame
from mazegenerator import MazeGenerator

from src.maze import EAST, NORTH, SOUTH, WEST, Maze
from src.player import Player
from src.tools import Tools
from src.ghost import Ghost

FPS = 60
CELL_SIZE = 40
GHOST_COLORS = ("red", "pink", "blue", "orange")

KEY_TO_DIRECTION = {
    pygame.K_UP: NORTH, pygame.K_w: NORTH,
    pygame.K_RIGHT: EAST, pygame.K_d: EAST,
    pygame.K_DOWN: SOUTH, pygame.K_s: SOUTH,
    pygame.K_LEFT: WEST, pygame.K_a: WEST,
}


class GameState(Enum):
    MAIN_MENU = 1
    CREDITS = 2
    INSTRUCTIONS = 3
    CHEAT_MODE = 4
    PLAYING = 5
    PAUSE = 6
    GAME_OVER = 7
    VICTORY = 8


class BaseState:
    def __init__(self, game):
        self.game = game

    def on_enter(self): pass
    def handle_event(self, event): pass
    def update(self, deltatime): pass
    def draw(self, deltatime): pass


class MainMenuState(BaseState):
    def __init__(self, game):
        super().__init__(game)
        self.options = ["Start", "Credits", "Instructions", "Cheat Mode", "Quit"]
        self.index = 0

    def on_enter(self):
        self.index = 0

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_UP, pygame.K_w):
            self.index = (self.index - 1) % len(self.options)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.index = (self.index + 1) % len(self.options)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            choice = self.options[self.index]
            if choice == "Start":
                self.game.reset_run()
                self.game.change_state(GameState.PLAYING)
            elif choice == "Credits":
                self.game.change_state(GameState.CREDITS)
            elif choice == "Instructions":
                self.game.change_state(GameState.INSTRUCTIONS)
            elif choice == "Cheat Mode":
                self.game.change_state(GameState.CHEAT_MODE)
            elif choice == "Quit":
                self.game.running = False

    def draw(self, deltatime):
        screen = self.game.screen
        screen.fill("black")
        w, h = screen.get_size()
        f_title = pygame.font.SysFont(None, 64)
        f_item = pygame.font.SysFont(None, 36)

        title = f_title.render("PAC-GAME", True, "yellow")
        screen.blit(title, title.get_rect(center=(w // 2, 100)))

        for i, option in enumerate(self.options):
            selected = i == self.index
            text = f"> {option}" if selected else f"  {option}"
            color = "yellow" if selected else "white"
            surf = f_item.render(text, True, color)
            screen.blit(surf, surf.get_rect(center=(w // 2, 220 + i * 50)))


class TextScreenState(BaseState):
    def __init__(self, game, title, lines):
        super().__init__(game)
        self.title = title
        self.lines = lines
        self.scroll = 0

    def on_enter(self):
        self.scroll = 0

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_DOWN, pygame.K_s):
            self.scroll += 35
        elif event.key in (pygame.K_UP, pygame.K_w):
            self.scroll = max(0, self.scroll - 35)
        elif event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.game.change_state(GameState.MAIN_MENU)

    def draw(self, deltatime):
        screen = self.game.screen
        screen.fill("black")
        f_title = pygame.font.SysFont(None, 48)
        f_line = pygame.font.SysFont(None, 30)

        screen.blit(f_title.render(self.title, True, "cyan"), (60, 50))
        for i, line in enumerate(self.lines):
            y = 130 + i * 40 - self.scroll
            screen.blit(f_line.render(line, True, "white"), (60, y))


class PauseState(BaseState):
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_p, pygame.K_ESCAPE):
                self.game.change_state(GameState.PLAYING)
            elif event.key == pygame.K_m:
                self.game.change_state(GameState.MAIN_MENU)

    def draw(self, deltatime):
        self.game.states[GameState.PLAYING]._draw(0, self.game)
        font = pygame.font.SysFont(None, 56)
        w, h = self.game.screen.get_size()
        surf = font.render("PAUSED - P: Resume | M: Menu", True, "yellow")
        self.game.screen.blit(surf, surf.get_rect(center=(w // 2, h // 2)))


class EndScreenState(BaseState):
    def __init__(self, game, text, color):
        super().__init__(game)
        self.text = text
        self.color = color

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                self.game.reset_run()
                self.game.change_state(GameState.PLAYING)
            elif event.key == pygame.K_m:
                self.game.change_state(GameState.MAIN_MENU)

    def draw(self, deltatime):
        screen = self.game.screen
        screen.fill("black")
        w, h = screen.get_size()
        f_big = pygame.font.SysFont(None, 60)
        f_small = pygame.font.SysFont(None, 32)

        t1 = f_big.render(self.text, True, self.color)
        t2 = f_small.render(f"Score: {self.game.score}", True, "white")
        t3 = f_small.render("R: Retry | M: Main Menu", True, "gray")

        screen.blit(t1, t1.get_rect(center=(w // 2, h // 2 - 50)))
        screen.blit(t2, t2.get_rect(center=(w // 2, h // 2)))
        screen.blit(t3, t3.get_rect(center=(w // 2, h // 2 + 50)))


class PlayingState(BaseState):
    def __init__(self, game):
        super().__init__(game)
        self.maze = None
        self.maze_adapter = None
        self.player = None
        self.ghosts = []
        self.init_playing(game)

    def init_playing(self, game):
        level = game.levels[game.level_rank]
        walls = MazeGenerator(
            size=(level["width"], level["height"]), perfect=False, seed=game.seed
        ).maze
        self.maze = Maze(walls, CELL_SIZE, game.screen.get_size())
        self.maze_adapter = self.maze
        self.revive_player()

    def revive_player(self):
        px, py = self.maze.center
        self.player = Player(px, py, 4, self.maze)
        self.ghosts = [Ghost(x, y, 3, self.maze) for x, y in self.maze.corners]

    @property
    def check_win(self):
        if self.maze is None:
            return False
        total = self.maze.width * self.maze.height
        super_zero = sum(row.count(0) for row in self.maze.super_pacgums)
        pac_zero = sum(row.count(0) for row in self.maze.pacgums)
        return super_zero == total and pac_zero == total

    def _next_level_or_win(self, game):
        if game.level_rank < len(game.config["levels"]) - 1:
            game.level_rank += 1
            game.lives = game.mount_lives
            self.init_playing(game)
        else:
            game.change_state(GameState.VICTORY)

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        game = self.game
        if event.key == pygame.K_p:
            game.change_state(GameState.PAUSE)
        elif event.key == pygame.K_ESCAPE:
            game.change_state(GameState.MAIN_MENU)
        elif event.key in KEY_TO_DIRECTION:
            self.player.next_dir = KEY_TO_DIRECTION[event.key]
        elif event.key == pygame.K_m:
            self.player.invesible = True
        elif event.key == pygame.K_k:
            self.player.speed += 1
        elif event.key == pygame.K_l:
            self.player.speed = max(1, self.player.speed - 1)
        elif event.key == pygame.K_o:
            self._next_level_or_win(game)

    def _update_ghost(self, deltatime, ghost: Ghost, player: Player, game):
        Tools.check_player_in_zone(ghost, player)

        if ghost.eaten:
            ghost.to_start_and_freez(deltatime)
            ghost.dead_timer += deltatime
            if ghost.dead_timer >= 6:
                ghost.revive()
        elif Tools._touching_player(ghost, player):
            if player.invesible:
                pass
            elif player.power:
                game.score += game.points_per_ghost
                ghost.eaten = True
                return
            elif game.lives > 1:
                game.lives -= 1
                self.revive_player()
                return
            else:
                game.lives = 0
                game.change_state(GameState.GAME_OVER)
                return

        if not ghost.eaten:
            if ghost.player_detectet_in_zone:
                if player.power:
                    ghost.running(deltatime, player, game)
                else:
                    ghost.chassing(deltatime, player)
            else:
                ghost.random_move(deltatime, player)

        if player.power:
            ghost.timer1 += deltatime
            ghost.timer2 += deltatime
            if ghost.timer2 >= 4.5:
                ghost.timer2 = 0.0
                ghost.start_to_return = True
            if ghost.timer1 >= 6:
                ghost.timer1 = 0.0
                player.power = False
        else:
            ghost.start_to_return = False
            ghost.timer1 = 0.0
            ghost.timer2 = 0.0

    def update(self, deltatime):
        game = self.game
        self.player.update(deltatime, game, self.ghosts)
        for ghost in self.ghosts:
            self._update_ghost(deltatime, ghost, self.player, game)
            if game.state != GameState.PLAYING:
                return
        if self.check_win:
            self._next_level_or_win(game)

    def draw(self, deltatime):
        self._draw(deltatime, self.game)

    def _draw(self, deltatime, game):
        game.screen.fill("black")
        self.maze._render_hud(game.screen, game.score, game.lives, game.level_rank)
        self.maze.draw(game.screen)
        self.player.draw_and_switch(game.screen, deltatime)
        for ghost, color in zip(self.ghosts, GHOST_COLORS):
            ghost.draw(game.screen, f"assets/ghost_images/{color}.png", self.player)


def build_states(game):
    return {
        GameState.MAIN_MENU: MainMenuState(game),
        GameState.CREDITS: TextScreenState(
            game, "CREDITS", ["Created by Adnane and Achraf", "Engine: Python & Pygame"]
        ),
        GameState.INSTRUCTIONS: TextScreenState(
            game,
            "INSTRUCTIONS",
            [
                "Move: Arrows or WASD",
                "Eat all pacgums and super pacgums",
                "Power-up lets you eat ghosts",
                "P: Pause | ESC: Menu",
            ],
        ),
        GameState.CHEAT_MODE: TextScreenState(
            game,
            "CHEAT MODE",
            ["M: Invincible", "K: Speed +1", "L: Speed -1", "O: Next level"],
        ),
        GameState.PLAYING: PlayingState(game),
        GameState.PAUSE: PauseState(game),
        GameState.GAME_OVER: EndScreenState(game, "GAME OVER", "red"),
        GameState.VICTORY: EndScreenState(game, "VICTORY!", "green"),
    }


class Game:
    def __init__(self, screen, config):
        self.screen = screen
        self.config = config
        self.levels = config["levels"]
        self.seed = config.get("seed")
        self.mount_lives = config.get("lives", 3)
        self.points_per_ghost = config.get("points_per_ghost", 200)

        self.level_rank = 0
        self.lives = self.mount_lives
        self.score = 0
        self.running = True
        self.clock = pygame.time.Clock()
        self.states = build_states(self)
        self.state = GameState.MAIN_MENU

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
