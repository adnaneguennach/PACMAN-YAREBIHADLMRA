
"""Maze logic (walls, neighbours, pellets), screen layout and drawing."""

from typing import List, Tuple

import pygame

from src.sprites import load_sprite

NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8

DIRECTIONS = {NORTH: (0, -1), EAST: (1, 0), SOUTH: (0, 1), WEST: (-1, 0)}

SOLID_CELL = 15  # a cell with all 4 walls: drawn as a full block

WALL_THICKNESS = 4
WALL_COLOR = "blue"

HUD_HEIGHT = 40  # space above the maze for the score line
HUD_FONT_SIZE = 36
HUD_SPACE = " " * 10  # space between the items of the score line

PACGUM_IMAGE = "assets/pacgum/pacgum.png"
SUPER_PACGUM_IMAGE = "assets/pacgum/super_pacgum.png"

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

        # 1 = there is a pellet in this cell, 0 = nothing (or already eaten)
        self.pacgums: List[List[int]] = []
        self.super_pacgums: List[List[int]] = []
        for y in range(self.height):
            pacgum_row = []
            super_row = []
            for x in range(self.width):
                is_corner = (x, y) in self.corners
                is_solid = walls[y][x] == SOLID_CELL
                pacgum_row.append(0 if is_corner or is_solid else 1)
                super_row.append(1 if is_corner else 0)
            self.pacgums.append(pacgum_row)
            self.super_pacgums.append(super_row)

        self.hud_font = pygame.font.SysFont(None, HUD_FONT_SIZE)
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

    @property
    def sprite_offset(self) -> int:
        """Sprites are smaller than a cell: shift them to be centered."""
        return self.cell_size // 6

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
        if maze_w >= self.screen_w or maze_h + HUD_HEIGHT >= self.screen_h:
            raise ValueError("Maze is too large for the screen resolution.")
        self.offset_x = (self.screen_w - maze_w) // 2
        self.offset_y = ((self.screen_h - maze_h) // 2) + HUD_HEIGHT

    # ---------------- drawing ----------------

    def draw(self, screen: pygame.Surface) -> None:
        """Draw every cell of the maze."""
        for y in range(self.height):
            for x in range(self.width):
                self._draw_walls(screen, x, y)
                self._draw_pellet(screen, x, y)

    def _draw_walls(self, screen: pygame.Surface, x: int, y: int) -> None:
        """Draw the walls of one cell as blue bars."""
        cell = self.walls[y][x]
        left, top = self.cell_to_pixel(x, y)
        size = self.cell_size
        thick = WALL_THICKNESS

        if cell == SOLID_CELL:
            pygame.draw.rect(screen, WALL_COLOR, (left, top, size, size))
        if cell & NORTH:
            pygame.draw.rect(screen, WALL_COLOR, (left, top, size, thick))
        if cell & SOUTH:
            pygame.draw.rect(
                screen, WALL_COLOR, (left, top + size, size, thick)
            )
        if cell & EAST:
            pygame.draw.rect(
                screen, WALL_COLOR, (left + size, top, thick, size)
            )
        if cell & WEST:
            pygame.draw.rect(screen, WALL_COLOR, (left, top, thick, size))

    def _draw_pellet(self, screen: pygame.Surface, x: int, y: int) -> None:
        """Draw the pacgum or the super-pacgum of one cell, if any."""
        left, top = self.cell_to_pixel(x, y)
        middle = (left + self.cell_size // 2, top + self.cell_size // 2)

        if self.pacgums[y][x] == 1:
            sprite = load_sprite(PACGUM_IMAGE)
        elif self.super_pacgums[y][x] == 1:
            sprite = load_sprite(SUPER_PACGUM_IMAGE)
        else:
            return
        screen.blit(sprite, sprite.get_rect(center=middle))

    def draw_hud(
        self,
        screen: pygame.Surface,
        score: int,
        lives: int,
        level: int,
        seconds_left: int,
    ) -> None:
        """Write score, lives, level and time above the maze."""
        text = HUD_SPACE.join([
            f"Score: {score}",
            f"Lives: {lives}",
            f"Level: {level + 1}",
            f"time: {seconds_left}",
        ])
        surface = self.hud_font.render(text, True, (255, 255, 255))
        screen.blit(surface, (self.offset_x, self.offset_y - HUD_HEIGHT))
