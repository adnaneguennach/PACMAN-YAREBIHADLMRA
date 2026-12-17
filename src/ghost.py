"""The ghosts: random walk, chase, flee and respawn behaviours."""

import random
from collections import deque
from typing import TYPE_CHECKING, Deque, List, Optional, Tuple

import pygame

from src.maze import Maze
from src.player import Player
from src.tools import Tools

if TYPE_CHECKING:
    from src.game_engine import GameEngine

Cell = Tuple[int, int]


class Ghost:
    """One ghost, living in a corner of the maze."""

    def __init__(self, x: int, y: int, speed: float, maze: Maze) -> None:
        """Place the ghost on its home cell (x, y)."""
        self.maze = maze
        self.x = x
        self.y = y
        self.default_x = x
        self.default_y = y
        self.px, self.py = self.maze.cell_to_pixel(self.x, self.y)
        self.speed = speed / 2
        self.dead_speed = speed * 4

        self.target_x = x
        self.target_y = y
        self.target_px = self.px
        self.target_py = self.py

        self.seen: Deque[Cell] = deque()
        self.range: List[Cell] = []

        self.player_detectet_in_zone = False
        self.eaten = False
        self.start_to_return = False

        self.timer1 = 0.0
        self.timer2 = 0.0
        self.dead_timer = 0.0

    def move_ghost(self) -> None:
        """Snap the ghost onto its target cell."""
        self.x = self.target_x
        self.y = self.target_y
        self.px = self.target_px
        self.py = self.target_py

    def set_target(self, x: int, y: int) -> None:
        """Choose the next cell to walk to."""
        nx, ny = self.maze.get_dir(x, y, self.x, self.y)
        self.target_x = self.x + nx
        self.target_y = self.y + ny
        self.target_px, self.target_py = self.maze.cell_to_pixel(
            self.target_x, self.target_y
        )

    def random_move(self, deltatime: float) -> None:
        """Wander, preferring cells that were not visited recently."""
        step = self.speed * deltatime * self.maze.cell_size
        dx = self.target_px - self.px
        dy = self.target_py - self.py
        dist = (dx**2 + dy**2) ** 0.5

        if dist <= step:
            self.move_ghost()

            neighbors = self.maze.reachable_neighbors(self.x, self.y)
            if not neighbors:
                return
            unseen = [n for n in neighbors if n not in self.seen]
            choises = unseen if unseen else neighbors
            x, y = random.choice(choises)
            if len(self.seen) < 3:
                self.seen.append((x, y))
            else:
                self.seen.popleft()
                self.seen.append((x, y))

            self.set_target(x, y)

        else:
            self.px += (dx / dist) * step
            self.py += (dy / dist) * step

    def chassing(self, deltatime: float, player: Player) -> None:
        """Walk along the shortest path toward the player."""
        step = self.speed * self.maze.cell_size * deltatime
        dx = self.target_px - self.px
        dy = self.target_py - self.py
        dist = (dx**2 + dy**2) ** 0.5

        if dist <= step:
            self.move_ghost()

            next_step = Tools.next_step_bfs(
                (self.x, self.y), (player.x, player.y), self.maze
            )
            if not next_step:
                return
            x, y = next_step
            self.set_target(x, y)
        else:
            self.px += (dx / dist) * step
            self.py += (dy / dist) * step

    def running(
        self, deltatime: float, player: Player, game: "GameEngine"
    ) -> None:
        """Flee from the player by maximising the path length."""
        if (self.x, self.y) in self.range:
            step = self.speed * deltatime * self.maze.cell_size
            dx = self.target_px - self.px
            dy = self.target_py - self.py
            dist = (dx ** 2 + dy ** 2) ** 0.5

            if dist <= step:
                self.move_ghost()

                neighbors = self.maze.reachable_neighbors(self.x, self.y)
                best_neighbor: Optional[Cell] = None
                best_dist = -1
                for neighbor in neighbors:
                    path = Tools.shortest_path(
                        neighbor, (player.x, player.y), self.maze
                    )
                    if path and len(path) > best_dist:
                        best_dist = len(path)
                        best_neighbor = neighbor

                if best_neighbor is None:
                    return

                x, y = best_neighbor
                self.set_target(x, y)
            else:
                self.px += (dx / dist) * step
                self.py += (dy / dist) * step

    def to_start_and_freez(self, deltatime: float) -> None:
        """Walk back (fast) to the home corner after being eaten."""
        step = self.dead_speed * deltatime * self.maze.cell_size
        dx = self.target_px - self.px
        dy = self.target_py - self.py
        dist = (dx ** 2 + dy ** 2) ** 0.5

        if dist <= step:
            self.move_ghost()

            if (self.x, self.y) == (self.default_x, self.default_y):
                return

            next_move_to_start = Tools.next_step_bfs(
                (self.x, self.y), (self.default_x, self.default_y), self.maze)
            if next_move_to_start is None:
                return

            x, y = next_move_to_start
            self.set_target(x, y)
        else:
            self.px += (dx / dist) * step
            self.py += (dy / dist) * step

    def revive(self) -> None:
        """Respawn on the home cell."""
        self.x, self.y = self.default_x, self.default_y
        self.px, self.py = self.maze.cell_to_pixel(self.x, self.y)
        self.target_x, self.target_y = self.x, self.y
        self.target_px, self.target_py = self.px, self.py
        self.seen.clear()
        self.dead_timer = 0.0
        self.eaten = False
        self.player_detectet_in_zone = False

    def draw_ghost(self, screen: pygame.Surface, ghost_png: str) -> None:
        """Blit one sprite at the ghost's position."""
        self.spirite = pygame.image.load(ghost_png)
        screen.blit(
            self.spirite,
            (
                self.px + self.maze.cell_size // 6,
                self.py + self.maze.cell_size // 6,
            ),
        )

    def draw(
        self, screen: pygame.Surface, ghost_png: str, player: Player
    ) -> None:
        """Draw the sprite matching the ghost's current state."""
        if not player.power and not self.eaten:
            image = ghost_png

        elif player.power and not self.eaten:
            if not self.start_to_return:
                image = "assets/ghost_images/powerup.png"
            else:
                image = "assets/ghost_images/ghost_return.png"

        else:
            image = "assets/ghost_images/dead.png"

        self.draw_ghost(screen, image)
