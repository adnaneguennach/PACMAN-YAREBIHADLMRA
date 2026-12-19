"""The game engine: configuration, highscores, main loop."""

import json
from typing import Any, Dict, List

import pygame

from src.config import ConfigParser
from src.playing import PlayingState
from src.screens import (
    EndScreenState,
    LeaderboardState,
    MainMenuState,
    PauseState,
    TextScreenState,
)
from src.states import FPS, MAX_NAME_LENGTH, BaseState, GameState


# --- ADDED: highscore name rule (letters, digits, spaces; 10 chars) ---
def clean_name(name: Any) -> str:
    """Keep only letters, digits and spaces, at most 10 characters."""
    if not isinstance(name, str):
        return ""
    kept = "".join(
        c for c in name if c.isascii() and (c.isalnum() or c == " ")
    )
    return kept.strip()[:MAX_NAME_LENGTH]
# --- END ADDED ---


class LeaderboardManager:
    """Persistent top-N highscores stored in a JSON file."""

    def __init__(
        self, filepath: str = "leaderboard.json", max_entries: int = 10
    ) -> None:
        """Load the existing highscores."""
        self.filepath = filepath
        self.max_entries = max_entries
        self.entries: List[Dict[str, Any]] = self.load()

    def load(self) -> List[Dict[str, Any]]:
        """Read the file; invalid entries are dropped, never fatal."""
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            return []
        # --- ADDED: keep only entries with a valid name and score ---
        if not isinstance(data, list):
            return []
        entries: List[Dict[str, Any]] = []
        for item in data:
            if not isinstance(item, dict):
                continue
            score = item.get("score")
            name = clean_name(item.get("name"))
            if (isinstance(score, int) and not isinstance(score, bool)
                    and score >= 0 and name):
                entries.append({"name": name, "score": score})
        entries.sort(key=lambda x: x["score"], reverse=True)
        return entries[: self.max_entries]
        # --- END ADDED ---

    def add_score(self, name: str, score: int) -> None:
        """Insert a score, keep the best ones and save the file."""
        # --- ADDED: sanitised name, non-negative score, safe saving ---
        entry_name = clean_name(name) or "PLAYER"
        self.entries.append({"name": entry_name, "score": max(0, int(score))})
        self.entries.sort(key=lambda x: x["score"], reverse=True)
        self.entries = self.entries[: self.max_entries]

        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(self.entries, f, indent=2)
        except OSError as error:
            print(f"[ERROR] cannot save highscores: {error}")
        # --- END ADDED ---


class GameEngine:
    """Owns the window, the states and the main loop."""

    def __init__(self, config_path: str) -> None:
        """Load the configuration and build every state."""
        config_obj = ConfigParser(config_path)
        self.config = config_obj.parsing_data()
        self.config_adapter()
        self.files_is_exist()

        pygame.init()
        self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        self.leaderboard = LeaderboardManager(self.highscore_filename)

        self.score = 0
        self.level_rank = 0
        self.running = True
        self.clock = pygame.time.Clock()

        self.playing = PlayingState(self)
        self.states: Dict[GameState, BaseState] = {
            GameState.MAIN_MENU: MainMenuState(self),
            GameState.CREDITS: TextScreenState(
                self,
                "CREDITS",
                ["Created by Adnane and Achraf", "Engine: Python & Pygame"],
            ),
            GameState.INSTRUCTIONS: TextScreenState(
                self,
                "INSTRUCTIONS",
                [
                    "Move: Arrows or WASD",
                    "Eat all pacgums and super pacgums",
                    "Power-up lets you eat ghosts",
                    "P: Pause | ESC: Menu",
                ],
            ),
            GameState.CHEAT_MODE: TextScreenState(
                self,
                "CHEAT MODE",
                [
                    "I: Invincible",
                    "K: Speed +1",
                    "L: Speed -1",
                    "N: Next level"
                ],
            ),
            GameState.PLAYING: self.playing,
            GameState.PAUSE: PauseState(self),
            GameState.GAME_OVER: EndScreenState(self, "GAME OVER", "red"),
            GameState.VICTORY: EndScreenState(self, "VICTORY!", "green"),
            GameState.LEADERBOARD: LeaderboardState(self),
        }
        self.state = GameState.MAIN_MENU

    def files_is_exist(self) -> None:
        """Exit with a clear message if an asset file is not readable."""
        assets = (
            "assets/ghost_images/blue.png",
            "assets/ghost_images/dead.png",
            "assets/ghost_images/ghost_return.png",
            "assets/ghost_images/orange.png",
            "assets/ghost_images/pink.png",
            "assets/ghost_images/powerup.png",
            "assets/ghost_images/red.png",
            "assets/pacgum/pacgum.png",
            "assets/pacgum/super_pacgum.png",
            "assets/player_images/right1.png",
            "assets/player_images/right2.png",
            "assets/player_images/right3.png",
            "assets/player_images/right4.png",
            "assets/player_images/left1.png",
            "assets/player_images/left2.png",
            "assets/player_images/left3.png",
            "assets/player_images/left4.png",
            "assets/player_images/bottom1.png",
            "assets/player_images/bottom2.png",
            "assets/player_images/bottom3.png",
            "assets/player_images/bottom4.png",
            "assets/player_images/top1.png",
            "assets/player_images/top2.png",
            "assets/player_images/top3.png",
            "assets/player_images/top4.png",
        )
        for image in assets:
            try:
                with open(
                    image,
                ) as _:
                    pass
            except (FileNotFoundError, PermissionError, Exception):
                print(f"Error: '{image}' not exist or access denied")
                exit()

    def config_adapter(self) -> None:
        """Copy the validated configuration into attributes."""
        self.highscore_filename = self.config.get(
            "highscore_filename", "leaderboard.json"
        )
        self.seed = self.config.get("seed", 42)
        self.points_per_pacgum = self.config.get("points_per_pacgum", 10)
        self.points_per_super_pacgum = self.config.get(
            "points_per_super_pacgum", 50
        )
        self.points_per_ghost = self.config.get("points_per_ghost", 200)
        self.mount_lives = self.config.get("lives", 3)
        self.lives = self.config.get("lives", 3)
        self.player_speed = self.config.get("player_speed", 5)
        self.ghost_speed = self.config.get("ghost_speed", 4)
        self.levels = self.config.get("levels", [{"width": 10, "height": 10}])
        self.level_max_time = self.config.get("level_max_time", 120)

    def change_state(self, new_state: GameState) -> None:
        """Switch to another state and notify it."""
        self.state = new_state
        self.states[self.state].on_enter()

    def reset_run(self) -> None:
        """Start a new game from level 1."""
        self.level_rank = 0
        self.lives = self.mount_lives
        self.score = 0
        self.playing.init_playing(self)

    def run(self) -> None:
        """Run the main loop until the player quits."""
        try:
            while self.running:
                deltatime = self.clock.tick(FPS) / 1000
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self.running = False
                        break
                    if (
                        event.type == pygame.KEYDOWN
                        and event.key == pygame.K_ESCAPE
                    ):
                        if self.state == GameState.MAIN_MENU:
                            self.running = False
                            break
                    self.states[self.state].handle_event(event)

                if not self.running:
                    break

                self.states[self.state].update(deltatime)
                self.states[self.state].draw(deltatime)
                pygame.display.flip()
            pygame.quit()
        except KeyboardInterrupt:
            pass
        except BaseException as e:
            print(e)
            exit()
