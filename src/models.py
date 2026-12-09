from pydantic import BaseModel, Field, ConfigDict
from typing import List


class LevelConfig(BaseModel):
    """Configuration for a single game level."""

    width: int = Field(ge=5)
    height: int = Field(default=15, ge=5)


class Config(BaseModel):
    """Store and validate the Pacman game configuration."""

    model_config = ConfigDict(extra="forbid")

    highscore_filename: str
    lives: int = Field(ge=1)
    points_per_pacgum: int = Field(ge=0)
    points_per_super_pacgum: int = Field(ge=0)
    points_per_ghost: int = Field(ge=0)
    player_speed: int = Field(ge=1)
    ghost_speed: int = Field(ge=1)
    level_max_time: int = Field(ge=1)
    seed: int = Field(ge=0)

    def validate_highscore_filename(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Highscore filename cannot be empty.")

        if not value.endswith(".json"):
            raise ValueError("Highscore filename must have a .json extension.")

        return value
