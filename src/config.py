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

    def parsing_data(self):
        try:
            self.read_config(self.path_config)
            if not ("levels" in self.config.keys()) or len(self.config["levels"]) == 0:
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
