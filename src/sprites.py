"""One helper to load an image from disk only once."""

from functools import lru_cache

import pygame


@lru_cache(maxsize=None)
def load_sprite(path: str) -> pygame.Surface:
    """Load an image the first time, then reuse it."""
    return pygame.image.load(path)
