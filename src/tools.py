"""Path-finding and ghost/player proximity helpers."""

from collections import deque
from typing import TYPE_CHECKING, Dict, List, Optional, Tuple

from src.maze import Maze
from src.player import Player

if TYPE_CHECKING:
    from src.ghost import Ghost

Cell = Tuple[int, int]


class Tools:
    """Static helpers shared by the ghosts."""

    @staticmethod
    def next_step_bfs(
        start: Cell, goal: Cell, maze: Maze
    ) -> Optional[Cell]:
        """Return the next cell to walk through to reach ``goal``."""
        if start == goal:
            return None

        queue = deque([start])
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
            previous = d[next_step]
            if previous is None:
                return None
            next_step = previous
        return next_step

    @staticmethod
    def shortest_path(
        start: Cell, goal: Cell, maze: Maze
    ) -> Optional[List[Cell]]:
        """Return the path cells from ``goal`` back to the first step."""
        if start == goal:
            return None

        queue = deque([start])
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
            previous = d[path[-1]]
            if previous is None:
                return None
            path.append(previous)

        return path

    @staticmethod
    def _touching_player(ghost: "Ghost", player: Player) -> bool:
        """Return True when the ghost overlaps the player."""
        dx = ghost.px - player.px
        dy = ghost.py - player.py
        dist = (dx**2 + dy**2) ** 0.5
        return bool(dist <= ghost.maze.cell_size // 2)

    @staticmethod
    def check_player_in_zone(ghost: "Ghost", player: Player) -> None:
        """Set whether the player is inside the ghost's detection zone."""
        Tools._update_range(ghost)
        if (player.x, player.y) in ghost.range:
            ghost.player_detectet_in_zone = True
        else:
            ghost.player_detectet_in_zone = False

    @staticmethod
    def _update_range(ghost: "Ghost") -> None:
        """Rebuild the list of cells the ghost can currently see."""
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
