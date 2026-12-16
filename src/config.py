import json
from .models import Config, LevelConfig
from pydantic import ValidationError


class ConfigParser:
    def __init__(self, config_path):
        self.config = {}
        self.path_config = config_path

    def read_config(self, filename):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                content = ""
                for line in f:
                    if line.strip().startswith("//"):
                        continue
                    if "//" in line:
                        line = line.split("//")[0]
                    content += line

                self.config = json.loads(content)
        except BaseException:
            pass

    def parsing_data(self):
        try:
            self.read_config(self.path_config)
            config = self.config.copy()
            if not ("levels" in config.keys()):
                levels = [{"width": 10, "height": 10}]
                self.config["levels"] = levels
            else:
                levels = config.pop("levels", None)
            c = Config(**config)
            for level in levels:
                LevelConfig(**level)
            config = c.model_dump()
            config["highscore_filename"] = c.validate_highscore_filename(
                config["highscore_filename"])
            config["levels"] = self.config["levels"]
            return config

        except ValidationError as error:
            errors = error.errors()
            for e in errors:
                print(f'[ERORR] config file error: {e["loc"]} {e["msg"]}')
            exit()

        except BaseException as error:
            print(f"[ERORR] config file error: {error}")
            exit()
