"""Ghost behaviour: wandering, chasing, fleeing, dying and drawing."""

import random
from collections import deque
from typing import TYPE_CHECKING, Deque, List, Optional

import pygame

from src.maze import Cell, Maze
from src.player import Player
from src.tools import Tools

if TYPE_CHECKING:
    from src.game_engine import GameEngine


class Ghost:
    """An enemy ghost living in the maze.

    Attributes:
        maze: Maze the ghost moves in.
        x: Current column.
        y: Current row.
        px: Current horizontal pixel position.
        py: Current vertical pixel position.
        speed: Speed in cells per second.
        dead_speed: Speed used to go back to the start once eaten.
        seen: Last cells visited while wandering.
        range: Cells forming the ghost's detection zone.
        player_detectet_in_zone: True if the player is in the zone.
        eaten: True while the ghost is dead.
        start_to_return: True when the power-up is about to end.
    """

    def __init__(self, x: int, y: int, speed: float, maze: Maze) -> None:
        """Create a ghost on a given cell.

        Args:
            x: Starting column.
            y: Starting row.
            speed: Base speed (the ghost walks at half of it).
            maze: Maze the ghost moves in.
        """
        self.maze = maze
        self.x = x
        self.y = y
        self.default_x = x
        self.default_y = y
        self.px: float
        self.py: float
        self.px, self.py = self.maze.cell_to_pixel(self.x, self.y)
        self.speed = speed / 2
        self.dead_speed = speed * 4

        self.target_x = x
        self.target_y = y
        self.target_px = self.px
        self.target_py = self.py

        self.seen: Deque[Cell] = deque()
        self.range: List[Cell] = []

        self.player_detectet_in_zone: bool = False
        self.eaten: bool = False
        self.start_to_return: bool = False

        self.timer1: float = 0
        self.timer2: float = 0
        self.dead_timer: float = 0

    def move_ghost(self) -> None:
        """Snap the ghost onto its target cell."""
        self.x = self.target_x
        self.y = self.target_y
        self.px = self.target_px
        self.py = self.target_py

    def set_target(self, x: int, y: int) -> None:
        """Set the next cell the ghost walks to.

        Args:
            x: Column of the next cell.
            y: Row of the next cell.
        """
        nx, ny = self.maze.get_dir(x, y, self.x, self.y)
        self.target_x = self.x + nx
        self.target_y = self.y + ny
        self.target_px, self.target_py = self.maze.cell_to_pixel(
            self.target_x, self.target_y
        )

    def random_move(self, deltatime: float) -> None:
        """Wander in the maze, preferring cells not seen recently.

        Args:
            deltatime: Time elapsed since the last frame, in seconds.
        """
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
        """Chase the player along the shortest path.

        Args:
            deltatime: Time elapsed since the last frame, in seconds.
            player: The player to chase.
        """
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
        """Run away from the player while the power-up is active.

        Args:
            deltatime: Time elapsed since the last frame, in seconds.
            player: The player to flee from.
            game: Game engine (kept for the caller's convenience).
        """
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
        """Walk quickly back to the starting cell after being eaten.

        Args:
            deltatime: Time elapsed since the last frame, in seconds.
        """
        step = self.dead_speed * deltatime * self.maze.cell_size
        dx = self.target_px - self.px
        dy = self.target_py - self.py
        dist = (dx ** 2 + dy ** 2) ** 0.5

        if dist <= step:
            self.move_ghost()

            if (self.x, self.y) == (self.default_x, self.default_y):
                return

            next_move_to_start = Tools.next_step_bfs(
                (self.x, self.y),
                (self.default_x, self.default_y),
                self.maze,
            )
            if next_move_to_start is None:
                return

            x, y = next_move_to_start
            self.set_target(x, y)
        else:
            self.px += (dx / dist) * step
            self.py += (dy / dist) * step

    def revive(self) -> None:
        """Bring the ghost back to life on its starting cell."""
        self.x, self.y = self.default_x, self.default_y
        self.px, self.py = self.maze.cell_to_pixel(self.x, self.y)
        self.target_x, self.target_y = self.x, self.y
        self.target_px, self.target_py = self.px, self.py
        self.seen.clear()
        self.dead_timer = 0
        self.eaten = False
        self.player_detectet_in_zone = False

    def draw_ghost(self, screen: pygame.Surface, ghost_png: str) -> None:
        """Draw one sprite of the ghost at its current position.

        Args:
            screen: Surface to draw on.
            ghost_png: Path of the image to draw.

        Raises:
            FileNotFoundError: If the image does not exist.
            pygame.error: If the image cannot be decoded.
        """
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
        """Draw the ghost with the sprite matching its state.

        Args:
            screen: Surface to draw on.
            ghost_png: Path of the sprite used in the normal state.
            player: The player (tells whether the power-up is active).
        """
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
