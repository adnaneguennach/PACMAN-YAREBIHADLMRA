"""Pydantic models used to validate the Pac-Man configuration file."""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class LevelConfig(BaseModel):
    """Configuration for a single game level.

    Attributes:
        width: Number of maze columns (at least 5).
        height: Number of maze rows (at least 5).
    """

    width: int = Field(ge=5)
    height: int = Field(ge=5)


class Config(BaseModel):
    """Store and validate the Pacman game configuration.

    Attributes:
        highscore_filename: Name of the JSON file storing the scores.
        lives: Number of lives at the start of a run.
        points_per_pacgum: Points earned for a pacgum.
        points_per_super_pacgum: Points earned for a super pacgum.
        points_per_ghost: Points earned for eating a ghost.
        player_speed: Player speed, in cells per second.
        ghost_speed: Ghost base speed, in cells per second.
        seed: Seed used to generate the first level.
        level_max_time: Time limit of a level, in seconds.
    """

    model_config = ConfigDict(extra="forbid")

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
        """Return a usable high-score file name.

        Args:
            value: Raw value read from the configuration file.

        Returns:
            The stripped file name if it is a non-empty string ending with
            ``.json``, otherwise the default ``"highscores.json"``.
        """
        if not isinstance(value, str):
            return "highscores.json"

        name: str = value.strip()

        if not name or not name.endswith(".json"):
            return "highscores.json"

        return name
