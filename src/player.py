"""The player (Pac-Man): movement, eating and drawing."""

from typing import TYPE_CHECKING, List, Optional

import pygame

from src.maze import Maze

if TYPE_CHECKING:
    from src.game_engine import GameEngine
    from src.ghost import Ghost


class Player:
    """Pac-Man, moving cell by cell through the maze."""

    DIRECTION_ANGLES = {1: 270, 2: 0, 4: 90, 8: 180}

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
        self.image_right = [
            "assets/player_images/right1.png",
            "assets/player_images/right2.png",
            "assets/player_images/right3.png",
            "assets/player_images/right4.png",
        ]
        self.image_left = [
            "assets/player_images/left1.png",
            "assets/player_images/left2.png",
            "assets/player_images/left3.png",
            "assets/player_images/left4.png",
        ]
        self.image_bottom = [
            "assets/player_images/bottom1.png",
            "assets/player_images/bottom2.png",
            "assets/player_images/bottom3.png",
            "assets/player_images/bottom4.png",
        ]
        self.image_top = [
            "assets/player_images/top1.png",
            "assets/player_images/top2.png",
            "assets/player_images/top3.png",
            "assets/player_images/top4.png",
        ]
        self.var = 0.0
        self.index = 0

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

    def draw_image(self, screen: pygame.Surface, player_png: str) -> None:
        """Blit one sprite at the player's position."""
        self.spirit = pygame.image.load(player_png)
        screen.blit(
            self.spirit,
            (
                self.px + self.maze.cell_size // 6,
                self.py + self.maze.cell_size // 6
            )
        )

    def draw_and_switch(
        self, screen: pygame.Surface, deltatime: float, images: List[str]
    ) -> None:
        """Draw the current frame, advancing the animation over time."""
        self.var += deltatime
        if self.var >= 0.1:
            self.var = 0.0
            self.index = (self.index + 1) % len(images)
            self.draw_image(screen, images[self.index])
        else:
            self.draw_image(screen, images[self.index])

    def draw(self, screen: pygame.Surface, deltatime: float) -> None:
        """Draw the player facing its current direction."""
        if self.current_dir == 1:
            self.draw_and_switch(screen, deltatime, self.image_top)
        elif self.current_dir == 4:
            self.draw_and_switch(screen, deltatime, self.image_bottom)
        elif self.current_dir == 8:
            self.draw_and_switch(screen, deltatime, self.image_left)
        elif self.current_dir == 2:
            self.draw_and_switch(screen, deltatime, self.image_right)
        else:
            self.draw_and_switch(screen, deltatime, self.image_right)
