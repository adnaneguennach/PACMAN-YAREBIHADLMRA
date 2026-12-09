import json
from .models import Config, LevelConfig
from pydantic import ValidationError

class ConfigParser:
    def __init__(self, config_path):
        self.config = None
        self.path_config = config_path

    def read_config(self, filename):
        with open(filename, "r", encoding="utf-8") as f:
            content = ""
            for line in f:
                if line.strip().startswith("//"):
                    continue
                if "//" in line:
                    line = line.split("//")[0]
                content += line

            self.config = json.loads(content)

    def parsing_data(self):
        try:
            self.read_config(self.path_config)
            config = self.config.copy()
            if not ("levels" in config.keys()):
                raise ValueError("[CONFIG ERROR]: Levels KEY Error")
            levels = config.pop("levels", None)
            c = Config(**config)
            c.validate_highscore_filename(config["highscore_filename"])
            for level in levels:
                LevelConfig(**level)
            return self.config

        except ValidationError as error:
            errors = error.errors()
            for e in errors:
                print(f"[ERORR] config file error: {e["loc"]} {e["msg"]}")
            exit()

        except BaseException as error:
            print(f"[ERORR] config file error: {error}")
            exit()
