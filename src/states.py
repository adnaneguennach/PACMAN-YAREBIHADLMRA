"""What every game state needs: the list of states and a base class."""

from enum import Enum
from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from src.game_engine import GameEngine

FPS = 60

# --- ADDED: highscore names are limited to 10 characters ---
MAX_NAME_LENGTH = 10
# --- END ADDED ---


class GameState(Enum):
    """Every screen the game can be in."""

    MAIN_MENU = 1
    CREDITS = 2
    INSTRUCTIONS = 3
    CHEAT_MODE = 4
    PLAYING = 5
    PAUSE = 6
    GAME_OVER = 7
    VICTORY = 8
    LEADERBOARD = 9


class BaseState:
    """Common interface of all states."""

    def __init__(self, game: "GameEngine") -> None:
        """Keep a reference to the engine."""
        self.game = game

    def on_enter(self) -> None:
        """Called when the state becomes active."""

    def handle_event(self, event: pygame.event.Event) -> None:
        """React to one pygame event."""

    def update(self, deltatime: float) -> None:
        """Advance the state logic."""

    def draw(self, deltatime: float) -> None:
        """Render the state."""
