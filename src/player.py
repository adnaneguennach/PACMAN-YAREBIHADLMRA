"""The player (Pac-Man): movement, eating and drawing."""

from typing import TYPE_CHECKING, List, Optional

import pygame

from src.maze import EAST, NORTH, SOUTH, WEST, Maze
from src.sprites import load_sprite

if TYPE_CHECKING:
    from src.game_engine import GameEngine
    from src.ghost import Ghost

ANIMATION_DELAY = 0.1  # seconds between two pictures
FRAMES_PER_DIRECTION = 4


class Player:
    """Pac-Man, moving cell by cell through the maze."""

    def __init__(self, x: int, y: int, speed: float, maze: Maze) -> None:
        """Place the player on cell (x, y)."""
        self.maze = maze
        self.x = x
        self.y = y
        self.default_x = x
        self.default_y = y
        self.px, self.py = self.maze.cell_to_pixel(self.x, self.y)
        self.speed = speed

        self.target_x = self.x
        self.target_y = self.y
        self.target_px = self.px
        self.target_py = self.py
        self.next_dir: Optional[int] = None
        self.current_dir: Optional[int] = None
        # 4 pictures per direction, played one after the other (animation)
        self.frames = {
            NORTH: self._load_frames("top"),
            EAST: self._load_frames("right"),
            SOUTH: self._load_frames("bottom"),
            WEST: self._load_frames("left"),
        }
        self.frame = 0
        self.animation_timer = 0.0

        self.power = False
        self.invesible = False

    def revive(self) -> None:
        """Put the player back on its starting cell."""
        self.x = self.default_x
        self.y = self.default_y
        self.px, self.py = self.maze.cell_to_pixel(self.x, self.y)
        self.target_x = self.x
        self.target_y = self.y
        self.target_px, self.target_py = self.maze.cell_to_pixel(
            self.x, self.y
        )

    def update(
        self, deltatime: float, game: "GameEngine", ghosts: List["Ghost"]
    ) -> None:
        """Move toward the target cell and eat what is on the way."""
        step = self.speed * self.maze.cell_size * deltatime
        dx = self.target_px - self.px
        dy = self.target_py - self.py
        dist = (dx**2 + dy**2) ** 0.5
        if dist <= step:
            self.px = self.target_px
            self.py = self.target_py
            self.x = self.target_x
            self.y = self.target_y

            if self.eat_pacgum(self.x, self.y):
                game.score += game.points_per_pacgum
            if self.eat_super_pacgum(self.x, self.y):
                game.score += game.points_per_super_pacgum
                for ghost in ghosts:
                    ghost.timer1 = 0
                    ghost.timer2 = 0
                    ghost.start_to_return = False
                self.power = True

            if self.next_dir is not None and self.maze.can_move(
                self.x, self.y, self.next_dir
            ):
                self.current_dir = self.next_dir
                self.next_dir = None
            if self.current_dir is not None and self.maze.can_move(
                self.x, self.y, self.current_dir
            ):
                nx, ny = self.maze.get_cor(self.current_dir)
                self.target_x = self.x + nx
                self.target_y = self.y + ny
                self.target_px, self.target_py = self.maze.cell_to_pixel(
                    self.target_x, self.target_y
                )

        else:
            self.px += (dx / dist) * step
            self.py += (dy / dist) * step

    def eat_pacgum(self, x: int, y: int) -> bool:
        """Eat the pacgum of the cell; return True if there was one."""
        if self.maze.pacgums[y][x] == 1:
            self.maze.pacgums[y][x] = 0
            return True
        return False

    def eat_super_pacgum(self, x: int, y: int) -> bool:
        """Eat the super-pacgum of the cell; True if there was one."""
        if self.maze.super_pacgums[y][x] == 1:
            self.maze.super_pacgums[y][x] = 0
            return True
        return False

    @staticmethod
    def _load_frames(name: str) -> List[pygame.Surface]:
        """Load the 4 pictures of one direction."""
        return [
            load_sprite(f"assets/player_images/{name}{i}.png")
            for i in range(1, FRAMES_PER_DIRECTION + 1)
        ]

    def draw(self, screen: pygame.Surface, deltatime: float) -> None:
        """Draw the player, looking where it goes (right at the start)."""
        # change picture every ANIMATION_DELAY seconds
        self.animation_timer += deltatime
        if self.animation_timer >= ANIMATION_DELAY:
            self.animation_timer = 0.0
            self.frame = (self.frame + 1) % FRAMES_PER_DIRECTION

        direction = self.current_dir or EAST
        sprite = self.frames[direction][self.frame]
        offset = self.maze.sprite_offset
        screen.blit(sprite, (self.px + offset, self.py + offset))
