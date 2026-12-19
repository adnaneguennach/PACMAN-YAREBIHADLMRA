"""Helper algorithms (path finding, proximity checks) used by the ghosts."""

from collections import deque
from typing import TYPE_CHECKING, Deque, Dict, List, Optional, cast

from src.maze import Cell, Maze
from src.player import Player

if TYPE_CHECKING:
    from src.ghost import Ghost


class Tools:
    """Collection of static helpers shared by the game entities."""

    @staticmethod
    def next_step_bfs(start: Cell, goal: Cell, maze: Maze) -> Optional[Cell]:
        """Find the first cell of the shortest path from start to goal.

        Args:
            start: Starting cell ``(x, y)``.
            goal: Target cell ``(x, y)``.
            maze: Maze in which the path is searched.

        Returns:
            The next cell to walk to, or None if ``start`` is ``goal`` or if
            the goal cannot be reached.
        """
        if start == goal:
            return None

        queue: Deque[Cell] = deque([start])
        d: Dict[Cell, Optional[Cell]] = {start: None}

        while queue:
            current = queue.popleft()

            if current == goal:
                break

            neighbors = maze.reachable_neighbors(*current)
            for neighbor in neighbors:
                if neighbor not in d:
                    d[neighbor] = current
                    queue.append(neighbor)

        if goal not in d:
            return None

        next_step = goal

        while d[next_step] != start:
            next_step = cast(Cell, d[next_step])
        return next_step

    @staticmethod
    def shortest_path(
        start: Cell, goal: Cell, maze: Maze
    ) -> Optional[List[Cell]]:
        """Compute the shortest path from start to goal with a BFS.

        Args:
            start: Starting cell ``(x, y)``.
            goal: Target cell ``(x, y)``.
            maze: Maze in which the path is searched.

        Returns:
            The cells of the path, from the goal back to the cell following
            ``start`` (``start`` itself is excluded), or None if ``start``
            is ``goal`` or if the goal cannot be reached.
        """
        if start == goal:
            return None

        queue: Deque[Cell] = deque([start])
        d: Dict[Cell, Optional[Cell]] = {start: None}

        while queue:
            current = queue.popleft()

            if current == goal:
                break

            neighbors = maze.reachable_neighbors(*current)
            for neighbor in neighbors:
                if neighbor not in d:
                    d[neighbor] = current
                    queue.append(neighbor)

        if goal not in d:
            return None

        path = [goal]

        while d[path[-1]] != start:
            path.append(cast(Cell, d[path[-1]]))

        return path

    @staticmethod
    def _touching_player(ghost: "Ghost", player: Player) -> bool:
        """Tell whether a ghost touches the player.

        Args:
            ghost: The ghost to test.
            player: The player.

        Returns:
            True if the distance between both sprites is at most half a cell.
        """
        dx = ghost.px - player.px
        dy = ghost.py - player.py
        dist: float = (dx**2 + dy**2) ** 0.5
        return dist <= ghost.maze.cell_size // 2

    @staticmethod
    def check_player_in_zone(ghost: "Ghost", player: Player) -> None:
        """Update whether the player is inside the ghost's detection zone.

        Args:
            ghost: The ghost whose ``player_detectet_in_zone`` is updated.
            player: The player.
        """
        Tools._update_range(ghost)
        if (player.x, player.y) in ghost.range:
            ghost.player_detectet_in_zone = True
        else:
            ghost.player_detectet_in_zone = False

    @staticmethod
    def _update_range(ghost: "Ghost") -> None:
        """Recompute the cells that make up the ghost's detection zone.

        Args:
            ghost: The ghost whose ``range`` list is rebuilt.
        """
        ghost.range = []
        for i in range(
            ghost.y - (ghost.maze.height // 3),
            ghost.y + (ghost.maze.height // 3),
        ):
            for j in range(
                ghost.x - (ghost.maze.width // 3),
                ghost.x + (ghost.maze.width // 3),
            ):
                if i < 0 or j < 0:
                    continue
                ghost.range.append((j, i))
