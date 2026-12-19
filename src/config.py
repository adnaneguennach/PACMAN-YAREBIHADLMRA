"""Read, clean and validate the Pac-Man JSON configuration file."""

import json
from typing import Any, Dict

from pydantic import ValidationError

from .models import Config, LevelConfig


class ConfigParser:
    """Load a JSON configuration file (with ``//`` comments) and validate it.

    Attributes:
        config: Configuration dictionary built so far.
        path_config: Path of the configuration file to read.
    """

    def __init__(self, config_path: str) -> None:
        """Initialise the parser.

        Args:
            config_path: Path of the configuration file.
        """
        self.config: Dict[str, Any] = {}
        self.path_config = config_path

    def read_config(self, filename: str) -> None:
        """Read a JSON file while ignoring ``//`` comments.

        The file is opened with a context manager so it is always closed.
        Any error (missing file, bad JSON, ...) is swallowed and leaves the
        configuration empty so that default values are used instead.

        Args:
            filename: Path of the configuration file.
        """
        try:
            with open(filename, "r", encoding="utf-8") as f:
                content = ""
                for line in f:
                    if line.strip().startswith("#"):
                        continue
                    if line.strip().startswith("//"):
                        continue
                    if "//" in line:
                        line = line.split("//")[0]
                    content += line

                self.config = json.loads(content)
        except BaseException:
            pass

    def parsing_data(self) -> Dict[str, Any]:
        """Read and validate the configuration.

        Returns:
            The validated configuration, including the ``levels`` list.
            The program exits with an error message if validation fails.
        """
        try:
            self.read_config(self.path_config)
            if (
                not ("levels" in self.config.keys())
                or len(self.config["levels"]) == 0
            ):
                levels = [{"width": 10, "height": 10}]
                self.config["levels"] = levels
            levels = self.config.pop("levels", None)

            c = Config(**self.config)
            self.config = c.model_dump()
            for level in levels:
                LevelConfig(**level)
            self.config["levels"] = levels

            self.config["highscore_filename"] = c.validate_highscore_filename(
                self.config["highscore_filename"])
            return self.config

        except ValidationError as error:
            errors = error.errors()
            for e in errors:
                print(f'[ERORR] config file error: {e["loc"]} {e["msg"]}')
            exit()

        except BaseException as error:
            print(f"[ERORR] config file error: {error}")
            exit()
