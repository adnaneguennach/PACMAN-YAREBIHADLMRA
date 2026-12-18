
"""Maze logic (walls, neighbours, pellets), screen layout and drawing."""

from typing import List, Tuple

import pygame

NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8

DIRECTIONS = {NORTH: (0, -1), EAST: (1, 0), SOUTH: (0, 1), WEST: (-1, 0)}

SOLID_CELLS = (15, 42)

WALL_THICKNESS = 2
WALL_COLOR = "blue"

Cell = Tuple[int, int]


class Maze:
    """A generated maze with its pellets and its on-screen layout."""

    def __init__(
        self,
        walls: List[List[int]],
        cell_size: int,
        screen_size: Tuple[int, int],
    ) -> None:
        """Build pellets and centre the maze on the screen."""
        self.walls = walls
        self.cell_size = cell_size
        self.height = len(walls)
        self.width = len(walls[0])

        self.corners = [
            (0, 0),
            (self.width - 1, 0),
            (0, self.height - 1),
            (self.width - 1, self.height - 1),
        ]
        self.center = (self.width // 2, self.height // 2)

        self.super_pacgums = [
            [1 if (i, j) in self.corners else 0 for i in range(self.width)]
            for j in range(self.height)
        ]

        self.pacgums = [
            [
                0 if walls[j][i] == 15 or (i, j) in self.corners else 1
                for i in range(self.width)
            ]
            for j in range(self.height)
        ]
        self.pacgum_img = pygame.image.load(
            "assets/pacgum/pacgum.png"
        )

        self.super_pacgum_img = pygame.image.load(
            "assets/pacgum/super_pacgum.png"
        )
        self.hud_size = 40
        try:
            self._center_on_screen(screen_size)
        except ValueError as e:
            print(e)
            exit()

    def get_cor(self, direction: int) -> Cell:
        """Return the (dx, dy) step of a direction bit."""
        return DIRECTIONS[direction]

    def get_dir(
        self, x: int, y: int, target_x: int, target_y: int
    ) -> Cell:
        """Return the (x, y) offset between two cells."""
        cor_x = x - target_x
        cor_y = y - target_y
        return cor_x, cor_y

    def in_bounds(self, x: int, y: int) -> bool:
        """Return True when the cell is inside the maze."""
        return 0 <= x < self.width and 0 <= y < self.height

    def has_wall(self, x: int, y: int, direction: int) -> bool:
        """Return True when a wall blocks ``direction`` from the cell."""
        return not self.in_bounds(x, y) or bool(self.walls[y][x] & direction)

    def can_move(self, x: int, y: int, direction: int) -> bool:
        """Return True when the cell can be left through ``direction``."""
        return not self.has_wall(x, y, direction)

    def reachable_neighbors(self, x: int, y: int) -> List[Cell]:
        """Return the cells directly reachable from the given cell."""
        return [
            (x + dx, y + dy)
            for direction, (dx, dy) in DIRECTIONS.items()
            if self.can_move(x, y, direction)
            and self.in_bounds(x + dx, y + dy)
        ]

    def cell_to_pixel(self, x: int, y: int) -> Cell:
        """Top-left pixel of a cell."""
        return (
            self.offset_x + x * self.cell_size,
            self.offset_y + y * self.cell_size,
        )

    def _center_on_screen(self, screen_size: Tuple[int, int]) -> None:
        """Compute the pixel offsets that centre the maze."""
        self.screen_w, self.screen_h = screen_size
        maze_w = self.width * self.cell_size
        maze_h = self.height * self.cell_size
        if maze_w >= self.screen_w or maze_h + self.hud_size >= self.screen_h:
            raise ValueError("Maze is too large for the screen resolution.")
        self.offset_x = (self.screen_w - maze_w) // 2
        self.offset_y = ((self.screen_h - maze_h) // 2) + self.hud_size

    def _render_maze(
        self, cell_value: int, x: int, y: int, screen: pygame.Surface
    ) -> None:
        """Draw the walls and the pellet of one cell."""
        pix, piy = self.cell_to_pixel(x, y)

        if cell_value == 15:
            pygame.draw.rect(
                screen,
                "blue",
                (pix, piy, self.cell_size, self.cell_size),
            )

        if cell_value & 1:
            pygame.draw.rect(screen, "blue", (pix, piy, self.cell_size, 4))
        if cell_value & 4:
            pygame.draw.rect(
                screen,
                "blue",
                (pix, piy + self.cell_size, self.cell_size, 4),
            )

        if cell_value & 2:
            pygame.draw.rect(
                screen,
                "blue",
                (pix + self.cell_size, piy, 4, self.cell_size),
            )

        if cell_value & 8:
            pygame.draw.rect(screen, "blue", (pix, piy, 4, self.cell_size))

        center_x = pix + self.cell_size // 2
        center_y = piy + self.cell_size // 2

        if self.pacgums[y][x] == 1:
            rect = self.pacgum_img.get_rect(center=(center_x, center_y))
            screen.blit(self.pacgum_img, rect)

        elif self.super_pacgums[y][x] == 1:
            rect = self.super_pacgum_img.get_rect(center=(center_x, center_y))
            screen.blit(self.super_pacgum_img, rect)

    def _render_hud(
        self,
        screen: pygame.Surface,
        score: int,
        lives: int,
        level: int,
        time: float,
        max_level_time: int
    ) -> None:
        """Draw score, lives, level and time above the maze."""
        if not hasattr(self, "font"):
            pygame.font.init()
        self.font = pygame.font.SysFont(None, 36)

        start_pointx = self.offset_x
        start_pointy = self.offset_y - self.hud_size
        time_integer = int(max_level_time - time)
        hud_string = (
            f"Score: {score}          Lives: {lives}          "
            f"Level: {level + 1}          time: {time_integer}"
        )
        text_surface = self.font.render(hud_string, True, (255, 255, 255))
        screen.blit(text_surface, (start_pointx, start_pointy))

    def draw(self, screen: pygame.Surface) -> None:
        """Draw every cell of the maze."""
        for row_index, row in enumerate(self.walls):
            for col_index, cell_value in enumerate(row):
                try:
                    self._render_maze(
                        cell_value, col_index, row_index, screen
                    )
                except ValueError as e:
                    print(e)
                    exit()
