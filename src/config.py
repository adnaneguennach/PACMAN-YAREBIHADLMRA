"""Configuration file loading and validation."""

import json
from typing import Any, Dict, Iterable, List

from pydantic import ValidationError

from .models import Config, LevelConfig

# --- ADDED: default level list, used when "levels" is missing/invalid ---
DEFAULT_LEVELS: List[Dict[str, int]] = [{"width": 10, "height": 10}]
# --- END ADDED ---


class ConfigParser:
    """Read a JSON file with comments and validate it."""

    def __init__(self, config_path: str) -> None:
        """Remember the path of the configuration file."""
        self.config: Dict[str, Any] = {}
        self.path_config = config_path

    @staticmethod
    def _strip_comments(lines: Iterable[str]) -> str:
        """Remove ``#`` and ``//`` comments from the given lines."""
        content = ""
        for line in lines:
            stripped = line.strip()
            # --- ADDED: lines starting with '#' are comments ---
            if stripped.startswith("#"):
                continue
            # --- END ADDED ---
            if stripped.startswith("//"):
                continue
            if "//" in line:
                line = line.split("//")[0]
            content += line
        return content

    def read_config(self, filename: str) -> None:
        """Load the file into ``self.config``; keep it empty on error."""
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.loads(self._strip_comments(f))
        # --- ADDED: report the problem and fall back to defaults ---
        except (OSError, ValueError) as error:
            print(f"[ERROR] cannot read config '{filename}': {error}. "
                  "Using default values.")
            return
        if not isinstance(data, dict):
            print("[ERROR] config must be a JSON object. "
                  "Using default values.")
            return
        # --- END ADDED ---
        self.config = data

    # --- ADDED: per-key validation that clamps to safe defaults ---
    def _valid_value(self, key: str, default: Any) -> Any:
        """Return the validated value of ``key`` or its default."""
        if key not in self.config:
            return default
        try:
            model = Config.model_validate({key: self.config[key]})
        except ValidationError as error:
            reason = error.errors()[0]["msg"]
            print(f"[WARNING] invalid '{key}': {reason}. "
                  f"Using default {default!r}.")
            return default
        return getattr(model, key)

    def _valid_levels(self) -> List[Dict[str, int]]:
        """Return the valid levels, or the default level list."""
        raw = self.config.get("levels", DEFAULT_LEVELS)
        if not isinstance(raw, list):
            print("[WARNING] 'levels' must be a list. Using default levels.")
            return list(DEFAULT_LEVELS)
        levels: List[Dict[str, int]] = []
        for index, level in enumerate(raw, start=1):
            try:
                checked = LevelConfig.model_validate(level)
            except ValidationError as error:
                reason = error.errors()[0]["msg"]
                print(f"[WARNING] level {index} ignored: {reason}.")
                continue
            levels.append({"width": checked.width, "height": checked.height})
        if not levels:
            print("[WARNING] no valid level found. Using default levels.")
            return list(DEFAULT_LEVELS)
        return levels
    # --- END ADDED ---

    def parsing_data(self) -> Dict[str, Any]:
        """Return the full configuration; never raises, never exits."""
        self.read_config(self.path_config)
        defaults = Config()
        # --- ADDED: every key is validated on its own ---
        result: Dict[str, Any] = {}
        for key in Config.model_fields:
            result[key] = self._valid_value(key, getattr(defaults, key))
        result["highscore_filename"] = defaults.validate_highscore_filename(
            result["highscore_filename"])
        result["levels"] = self._valid_levels()
        # --- END ADDED ---
        return result
