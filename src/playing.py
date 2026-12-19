"""The game itself: maze, player, ghosts, level timer and HUD."""

from typing import TYPE_CHECKING, Dict

import pygame
from mazegenerator import MazeGenerator

from src.ghost import Ghost
from src.maze import EAST, NORTH, SOUTH, WEST, Maze
from src.player import Player
from src.states import BaseState, GameState
from src.tools import Tools

if TYPE_CHECKING:
    from src.game_engine import GameEngine

CELL_SIZE = 40  # size of one maze cell, in pixels
GHOST_COLORS = ("red", "pink", "blue", "orange")  # one color per corner

# ---- times, in seconds ----
POWER_DURATION = 6.0     # how long a super-pacgum makes ghosts edible
GHOSTS_BLINK_AFTER = 4.5  # ghosts start to blink this long after the power
GHOST_RESPAWN_TIME = 6.0  # an eaten ghost comes back after this

KEY_TO_DIRECTION: Dict[int, int] = {
    pygame.K_UP: NORTH, pygame.K_w: NORTH,
    pygame.K_RIGHT: EAST, pygame.K_d: EAST,
    pygame.K_DOWN: SOUTH, pygame.K_s: SOUTH,
    pygame.K_LEFT: WEST, pygame.K_a: WEST,
}


class PlayingState(BaseState):
    """The actual game: maze, player, ghosts and the level timer."""

    def __init__(self, game: "GameEngine") -> None:
        """Build the first level."""
        super().__init__(game)
        self.time = 0.0
        self.init_playing(game)

    # ---------------- setting up a level ----------------

    def init_playing(self, game: "GameEngine") -> None:
        """Generate the maze of the current level and place everyone."""
        self.time = 0.0
        level = game.levels[game.level_rank]
        size = (level["width"], level["height"])

        if game.level_rank == 0:
            walls = MazeGenerator(size=size, perfect=False,
                                  seed=game.seed).maze
        else:
            walls = MazeGenerator(size=size, perfect=False).maze
        self.maze = Maze(walls, CELL_SIZE, game.screen.get_size())
        self.revive_player()

    def revive_player(self) -> None:
        """Put the player in the centre and the ghosts in the corners."""
        px, py = self.maze.center
        self.player = Player(px, py, self.game.player_speed, self.maze)
        self.ghosts = [
            Ghost(x, y, self.game.ghost_speed, self.maze)
            for x, y in self.maze.corners
        ]

    # ---------------- keys ----------------

    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle the game keys (movement, pause and cheat keys)."""
        if event.type != pygame.KEYDOWN:
            return
        game = self.game
        if event.key == pygame.K_p:
            game.change_state(GameState.PAUSE)
        elif event.key == pygame.K_ESCAPE:
            game.change_state(GameState.MAIN_MENU)
        elif event.key in KEY_TO_DIRECTION:
            self.player.next_dir = KEY_TO_DIRECTION[event.key]
        elif event.key == pygame.K_i:
            self.player.invesible = not self.player.invesible
        elif event.key == pygame.K_k:
            self.player.speed += 1
        elif event.key == pygame.K_l:
            self.player.speed = max(1, self.player.speed - 1)
        elif event.key == pygame.K_n:
            self._next_level_or_win(game)

    # ---------------- game logic ----------------

    def check_win(self) -> bool:
        """Return True when every pacgum has been eaten."""
        total = self.maze.width * self.maze.height
        super_zero = sum(row.count(0) for row in self.maze.super_pacgums)
        pac_zero = sum(row.count(0) for row in self.maze.pacgums)
        return super_zero == total and pac_zero == total

    def _next_level_or_win(self, game: "GameEngine") -> None:
        """Start the next level or show the victory screen."""
        if game.level_rank < len(game.levels) - 1:
            game.level_rank += 1
            self.init_playing(game)
        else:
            game.change_state(GameState.VICTORY)

    def _update_ghost(
        self,
        deltatime: float,
        ghost: Ghost,
        player: Player,
        game: "GameEngine",
    ) -> None:
        """Update one ghost: collisions, movement and power timers."""
        Tools.check_player_in_zone(ghost, player)

        if ghost.eaten:
            ghost.to_start_and_freez(deltatime)
            ghost.dead_timer += deltatime
            if ghost.dead_timer >= GHOST_RESPAWN_TIME:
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
                game.change_state(GameState.GAME_OVER)
                return

        if not ghost.eaten:
            if ghost.player_detectet_in_zone:
                if player.power:
                    ghost.running(deltatime, player, game)
                else:
                    ghost.chassing(deltatime, player)
            else:
                ghost.random_move(deltatime)

        if player.power:
            ghost.timer1 += deltatime
            ghost.timer2 += deltatime
            if ghost.timer2 >= GHOSTS_BLINK_AFTER:
                ghost.timer2 = 0.0
                ghost.start_to_return = True
            if ghost.timer1 >= POWER_DURATION:
                ghost.timer1 = 0.0
                player.power = False
        else:
            ghost.start_to_return = False
            ghost.timer1 = 0.0
            ghost.timer2 = 0.0

    def update(self, deltatime: float) -> None:
        """Advance the level timer, the player and the ghosts."""
        self.time += deltatime
        if self.time >= self.game.level_max_time:
            self.game.change_state(GameState.GAME_OVER)
            return
        self.player.update(deltatime, self.game, self.ghosts)
        for ghost in self.ghosts:
            self._update_ghost(deltatime, ghost, self.player, self.game)
            if self.game.state != GameState.PLAYING:
                return
        if self.check_win():
            self._next_level_or_win(self.game)

    # ---------------- drawing ----------------

    def draw(self, deltatime: float) -> None:
        """Draw the HUD, the maze, the player and the ghosts."""
        screen = self.game.screen
        screen.fill("black")

        seconds_left = int(self.game.level_max_time - self.time)
        self.maze.draw_hud(
            screen, self.game.score, self.game.lives,
            self.game.level_rank, seconds_left,
        )
        self.maze.draw(screen)
        self.player.draw(screen, deltatime)
        for ghost, color in zip(self.ghosts, GHOST_COLORS):
            ghost.draw(screen, f"assets/ghost_images/{color}.png", self.player)
