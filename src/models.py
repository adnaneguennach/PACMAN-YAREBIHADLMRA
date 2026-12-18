"""Pydantic models used to validate the game configuration."""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class LevelConfig(BaseModel):
    """Configuration for a single game level."""

    width: int = Field(ge=5)
    height: int = Field(ge=5)


class Config(BaseModel):
    """Store and validate the Pacman game configuration."""

    # --- ADDED: unknown keys are ignored instead of being fatal ---
    model_config = ConfigDict(extra="ignore")
    # --- END ADDED ---

    highscore_filename: str = Field(default="highscores.json")
    lives: int = Field(ge=1, default=3)
    points_per_pacgum: int = Field(ge=0, default=10)
    points_per_super_pacgum: int = Field(ge=0, default=50)
    points_per_ghost: int = Field(ge=0, default=200)
    player_speed: float = Field(ge=1, default=4)
    ghost_speed: float = Field(ge=1, default=3)
    seed: int = Field(ge=0, default=42)
    level_max_time: int = Field(ge=10, default=120)

    def validate_highscore_filename(self, value: Any) -> str:
        """Return a usable highscore filename (a non-empty ``.json``)."""
        if not isinstance(value, str):
            return "highscores.json"

        value = value.strip()

        if not value or not value.endswith(".json"):
            return "highscores.json"

        return str(value)
