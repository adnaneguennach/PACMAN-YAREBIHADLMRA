"""Player (Pac-Man) movement, pellet eating and sprite animation."""

from typing import TYPE_CHECKING, Dict, List, Optional

import pygame

from src.maze import Maze

if TYPE_CHECKING:
    from src.game_engine import GameEngine
    from src.ghost import Ghost


class Player:
    """The Pac-Man controlled by the user.

    Attributes:
        maze: Maze the player moves in.
        x: Current column.
        y: Current row.
        px: Current horizontal pixel position.
        py: Current vertical pixel position.
        speed: Speed in cells per second.
        next_dir: Direction requested by the user, if any.
        current_dir: Direction the player is currently moving in.
        power: True while a super pacgum is active.
        invesible: True when the cheat-mode invincibility is on.
    """

    DIRECTION_ANGLES: Dict[int, int] = {1: 270, 2: 0, 4: 90, 8: 180}

    def __init__(self, x: int, y: int, speed: float, maze: Maze) -> None:
        """Create the player on a given cell.

        Args:
            x: Starting column.
            y: Starting row.
            speed: Speed in cells per second.
            maze: Maze the player moves in.
        """
        self.maze = maze
        self.x = x
        self.y = y
        self.default_x = x
        self.default_y = y
        self.px: float
        self.py: float
        self.px, self.py = self.maze.cell_to_pixel(self.x, self.y)
        self.speed = speed

        self.target_x = self.x
        self.target_y = self.y
        self.target_px = self.px
        self.target_py = self.py
        self.next_dir: Optional[int] = None
        self.current_dir: Optional[int] = None
        self.image_right: List[str] = [
            "assets/player_images/right1.png",
            "assets/player_images/right2.png",
            "assets/player_images/right3.png",
            "assets/player_images/right4.png",
        ]
        self.image_left: List[str] = [
            "assets/player_images/left1.png",
            "assets/player_images/left2.png",
            "assets/player_images/left3.png",
            "assets/player_images/left4.png",
        ]
        self.image_bottom: List[str] = [
            "assets/player_images/bottom1.png",
            "assets/player_images/bottom2.png",
            "assets/player_images/bottom3.png",
            "assets/player_images/bottom4.png",
        ]
        self.image_top: List[str] = [
            "assets/player_images/top1.png",
            "assets/player_images/top2.png",
            "assets/player_images/top3.png",
            "assets/player_images/top4.png",
        ]
        self.var: float = 0
        self.index: int = 0

        self.power: bool = False
        self.invesible: bool = False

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
        self,
        deltatime: float,
        game: "GameEngine",
        ghosts: List["Ghost"],
    ) -> None:
        """Move the player, eat pellets and pick the next direction.

        Args:
            deltatime: Time elapsed since the last frame, in seconds.
            game: Game engine holding the score and the point values.
            ghosts: Ghosts to reset when a super pacgum is eaten.
        """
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
                pass
            if self.eat_super_pacgum(self.x, self.y):
                game.score += game.points_per_super_pacgum
                for ghost in ghosts:
                    ghost.timer1 = 0
                    ghost.timer2 = 0
                    ghost.start_to_return = False
                self.power = True
                pass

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
        """Eat the pacgum on a cell, if any.

        Args:
            x: Column of the cell.
            y: Row of the cell.

        Returns:
            True if a pacgum was eaten.
        """
        if self.maze.pacgums[y][x] == 1:
            self.maze.pacgums[y][x] = 0
            return True
        return False

    def eat_super_pacgum(self, x: int, y: int) -> bool:
        """Eat the super pacgum on a cell, if any.

        Args:
            x: Column of the cell.
            y: Row of the cell.

        Returns:
            True if a super pacgum was eaten.
        """
        if self.maze.super_pacgums[y][x] == 1:
            self.maze.super_pacgums[y][x] = 0
            return True
        return False

    def draw_image(self, screen: pygame.Surface, player_png: str) -> None:
        """Draw one sprite of the player at its current position.

        Args:
            screen: Surface to draw on.
            player_png: Path of the image to draw.

        Raises:
            FileNotFoundError: If the image does not exist.
            pygame.error: If the image cannot be decoded.
        """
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
        """Draw the current animation frame and advance it over time.

        Args:
            screen: Surface to draw on.
            deltatime: Time elapsed since the last frame, in seconds.
            images: Paths of the animation frames.
        """
        self.var += deltatime
        if self.var >= 0.1:
            self.var = 0
            self.index = (self.index + 1) % len(images)
            self.draw_image(screen, images[self.index])
        else:
            self.draw_image(screen, images[self.index])

    def draw(self, screen: pygame.Surface, deltatime: float) -> None:
        """Draw the player with the animation matching its direction.

        Args:
            screen: Surface to draw on.
            deltatime: Time elapsed since the last frame, in seconds.
        """
        if self.current_dir == 1:
            self.draw_and_switch(screen, deltatime, self.image_top)
        elif self.current_dir == 2:
            self.draw_and_switch(screen, deltatime, self.image_right)
        elif self.current_dir == 4:
            self.draw_and_switch(screen, deltatime, self.image_bottom)
        elif self.current_dir == 8:
            self.draw_and_switch(screen, deltatime, self.image_left)
        else:
            self.draw_and_switch(screen, deltatime, self.image_right)
