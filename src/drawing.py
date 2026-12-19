"""Tiny helpers to write text on the screen."""

from functools import lru_cache
from typing import Tuple, Union

import pygame

Color = Union[str, Tuple[int, int, int]]


@lru_cache(maxsize=None)
def get_font(size: int) -> pygame.font.Font:
    """Return the default font at a given size (created only once)."""
    return pygame.font.SysFont(None, size)


def draw_centered(
    screen: pygame.Surface,
    font: pygame.font.Font,
    text: str,
    color: Color,
    x: int,
    y: int,
) -> None:
    """Write a text whose CENTER is at (x, y)."""
    surface = font.render(text, True, color)
    screen.blit(surface, surface.get_rect(center=(x, y)))


def draw_left(
    screen: pygame.Surface,
    font: pygame.font.Font,
    text: str,
    color: Color,
    x: int,
    y: int,
) -> None:
    """Write a text whose TOP-LEFT corner is at (x, y)."""
    surface = font.render(text, True, color)
    screen.blit(surface, surface.get_rect(topleft=(x, y)))
