"""Maze logic (walls, neighbours, pellets), screen layout and drawing."""

from typing import Dict, List, Tuple

import pygame

NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8

Cell = Tuple[int, int]

DIRECTIONS: Dict[int, Cell] = {
    NORTH: (0, -1),
    EAST: (1, 0),
    SOUTH: (0, 1),
    WEST: (-1, 0),
}

SOLID_CELLS = (15, 42)

WALL_THICKNESS = 2
WALL_COLOR = "blue"


class Maze:
    """A maze made of cells, with pellets, screen layout and rendering.

    Each cell value is a bit mask of the walls around the cell
    (``NORTH``, ``EAST``, ``SOUTH`` and ``WEST``).

    Attributes:
        walls: Grid of wall bit masks, indexed ``walls[y][x]``.
        cell_size: Size of a cell, in pixels.
        width: Number of columns.
        height: Number of rows.
        corners: The four corner cells (ghost spawn points).
        center: The central cell (player spawn point).
        super_pacgums: Grid of super pacgums (1 = present, 0 = eaten).
        pacgums: Grid of pacgums (1 = present, 0 = eaten).
    """

    def __init__(
        self,
        walls: List[List[int]],
        cell_size: int,
        screen_size: Tuple[int, int],
    ) -> None:
        """Build the maze, load the pellet sprites and centre it.

        Args:
            walls: Grid of wall bit masks, indexed ``walls[y][x]``.
            cell_size: Size of a cell, in pixels.
            screen_size: Size of the screen as ``(width, height)``.
        """
        self.walls = walls
        self.cell_size = cell_size
        self.height = len(walls)
        self.width = len(walls[0])

        self.corners: List[Cell] = [
            (0, 0),
            (self.width - 1, 0),
            (0, self.height - 1),
            (self.width - 1, self.height - 1),
        ]
        self.center: Cell = (self.width // 2, self.height // 2)

        self.super_pacgums: List[List[int]] = [
            [
                1
                if (i == 0 and j == 0)
                or (i == 0 and j == self.height - 1)
                or (i == self.width - 1 and j == 0)
                or (i == self.width - 1 and j == self.height - 1)
                else 0
                for i in range(self.width)
            ]
            for j in range(self.height)
        ]

        self.pacgums: List[List[int]] = [
            [
                0
                if walls[j][i] == 15
                or (i in (0, self.width - 1) and j in (0, self.height - 1))
                else 1
                for i in range(self.width)
            ]
            for j in range(self.height)
        ]
        self.pacgum_img: pygame.Surface
        self.super_pacgum_img: pygame.Surface
        try:
            self.pacgum_img = pygame.image.load(
                "assets/pacgum/pacgum.png"
            )

            self.super_pacgum_img = pygame.image.load(
                "assets/pacgum/super_pacgum.png"
            )
        except (pygame.error, FileNotFoundError) as e:
            print(e)
            exit()
        self.hud_size = 40
        try:
            self._center_on_screen(screen_size)
        except ValueError as e:
            print(e)
            exit()

    def get_cor(self, direction: int) -> Cell:
        """Return the ``(dx, dy)`` offset of a direction.

        Args:
            direction: One of ``NORTH``, ``EAST``, ``SOUTH``, ``WEST``.

        Returns:
            The offset to add to a cell to move in that direction.
        """
        return DIRECTIONS[direction]

    def get_dir(self, x: int, y: int, target_x: int, target_y: int) -> Cell:
        """Return the difference between two cells.

        Args:
            x: Column of the first cell.
            y: Row of the first cell.
            target_x: Column of the second cell.
            target_y: Row of the second cell.

        Returns:
            The tuple ``(x - target_x, y - target_y)``.
        """
        cor_x = x - target_x
        cor_y = y - target_y
        return cor_x, cor_y

    def in_bounds(self, x: int, y: int) -> bool:
        """Tell whether a cell is inside the maze.

        Args:
            x: Column of the cell.
            y: Row of the cell.

        Returns:
            True if the cell is inside the maze grid.
        """
        return 0 <= x < self.width and 0 <= y < self.height

    def has_wall(self, x: int, y: int, direction: int) -> bool:
        """Tell whether a cell has a wall on one side.

        Args:
            x: Column of the cell.
            y: Row of the cell.
            direction: Side to test (``NORTH``, ``EAST``, ...).

        Returns:
            True if there is a wall (or the cell is out of the maze).
        """
        return not self.in_bounds(x, y) or bool(self.walls[y][x] & direction)

    def can_move(self, x: int, y: int, direction: int) -> bool:
        """Tell whether one can leave a cell in a given direction.

        Args:
            x: Column of the cell.
            y: Row of the cell.
            direction: Direction to test.

        Returns:
            True if there is no wall in that direction.
        """
        return not self.has_wall(x, y, direction)

    def reachable_neighbors(self, x: int, y: int) -> List[Cell]:
        """List the neighbour cells reachable from a cell.

        Args:
            x: Column of the cell.
            y: Row of the cell.

        Returns:
            The neighbouring cells that are not separated by a wall.
        """
        return [
            (x + dx, y + dy)
            for direction, (dx, dy) in DIRECTIONS.items()
            if self.can_move(x, y, direction)
            and self.in_bounds(x + dx, y + dy)
        ]

    def cell_to_pixel(self, x: int, y: int) -> Cell:
        """Return the top-left pixel of a cell.

        Args:
            x: Column of the cell.
            y: Row of the cell.

        Returns:
            The ``(px, py)`` position of the cell on the screen.
        """
        return (
            self.offset_x + x * self.cell_size,
            self.offset_y + y * self.cell_size,
        )

    def _center_on_screen(self, screen_size: Tuple[int, int]) -> None:
        """Compute the offsets that centre the maze on the screen.

        Args:
            screen_size: Size of the screen as ``(width, height)``.

        Raises:
            ValueError: If the maze does not fit on the screen.
        """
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
        """Draw one cell: its walls and the pellet it may contain.

        Args:
            cell_value: Wall bit mask of the cell.
            x: Column of the cell.
            y: Row of the cell.
            screen: Surface to draw on.
        """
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
            rect = self.super_pacgum_img.get_rect(
                center=(center_x, center_y)
            )
            screen.blit(self.super_pacgum_img, rect)

    def _render_hud(
        self,
        screen: pygame.Surface,
        score: int,
        lives: int,
        level: int,
        time: float,
        level_max_time: int,
    ) -> None:
        """Draw the heads-up display (score, lives, level, remaining time).

        Args:
            screen: Surface to draw on.
            score: Current score.
            lives: Remaining lives.
            level: Zero-based index of the current level.
            time: Time elapsed in the level, in seconds.
            level_max_time: Time limit of the level, in seconds.
        """
        if not hasattr(self, "font"):
            pygame.font.init()
        self.font = pygame.font.SysFont(None, 36)

        start_pointx = self.offset_x
        start_pointy = self.offset_y - self.hud_size
        time_integer = int(level_max_time - time)
        hud_string = (
            f"Score: {score}          "
            f"Lives: {lives}          "
            f"Level: {level + 1}          "
            f"time: {time_integer}"
        )
        text_surface = self.font.render(hud_string, True, (255, 255, 255))
        screen.blit(text_surface, (start_pointx, start_pointy))

    def draw(self, screen: pygame.Surface) -> None:
        """Draw the whole maze.

        Args:
            screen: Surface to draw on.
        """
        for row_index, row in enumerate(self.walls):
            for col_index, cell_value in enumerate(row):
                try:
                    self._render_maze(
                        cell_value, col_index, row_index, screen
                    )
                except ValueError as e:
                    print(e)
                    exit()
