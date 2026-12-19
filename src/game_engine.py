"""Game engine: leaderboard storage, state machine and main loop."""

import json
import os
from typing import Any, Dict, List, Optional

import pygame

from src.config import ConfigParser
from src.states import (
    FPS,
    EndScreenState,
    GameState,
    LeaderboardState,
    MainMenuState,
    PauseState,
    PlayingState,
    TextScreenState,
)


class LeaderboardManager:
    """Load, update and save the best scores in a JSON file.

    Attributes:
        filepath: Path of the JSON file holding the scores.
        max_entries: Maximum number of scores kept.
        entries: Scores as dictionaries with ``name`` and ``score`` keys.
    """

    def __init__(
        self, filepath: str = "leaderboard.json", max_entries: int = 10
    ) -> None:
        """Load the existing scores.

        Args:
            filepath: Path of the JSON file holding the scores.
            max_entries: Maximum number of scores kept.
        """
        self.filepath = filepath
        self.max_entries = max_entries
        self.entries: List[Dict[str, Any]] = self.load()

    def load(self) -> List[Dict[str, Any]]:
        """Read the scores from the file.

        Returns:
            The best scores, sorted in descending order. An empty list is
            returned if the file is missing or invalid.
        """
        if not os.path.exists(self.filepath):
            return []
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data: List[Dict[str, Any]] = json.load(f)
            return sorted(data, key=lambda x: x["score"], reverse=True)[
                : self.max_entries
            ]
        except (OSError, ValueError, KeyError, TypeError):
            return []

    def add_score(self, name: Optional[str], score: int) -> None:
        """Add a score and save the leaderboard.

        A failure to write the file is reported on the console instead of
        crashing the game.

        Args:
            name: Name of the player (truncated to 10 characters).
            score: Score reached by the player.
        """
        clean_name = (name or "").strip()[:10] or "PLAYER"
        for element in self.entries:
            if clean_name == element["name"]:
                element["score"] = max(score, element["score"])
            else:
                self.entries.append({"name": clean_name, "score": int(score)})

        if len(self.entries) == 0:
            self.entries.append({"name": clean_name, "score": int(score)})
        sorted(self.entries, key=lambda x: x["score"], reverse=True)
        self.entries = self.entries[: self.max_entries]

        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(self.entries, f, indent=2)
        except OSError as e:
            print(f"Error: cannot save the leaderboard: {e}")


class GameEngine:
    """Own the window, the game states and the main loop.

    Attributes:
        config: Validated configuration dictionary.
        screen: The pygame display surface.
        leaderboard: Manager of the best scores.
        score: Score of the current run.
        lives: Remaining lives of the current run.
        level_rank: Zero-based index of the current level.
        running: False when the main loop must stop.
        states: Mapping of every ``GameState`` to its state object.
        state: The state currently active.
    """

    def __init__(self, config_path: str) -> None:
        """Load the configuration, open the window and build the states.

        Args:
            config_path: Path of the JSON configuration file.
        """
        config_obj = ConfigParser(config_path)
        self.config: Dict[str, Any] = config_obj.parsing_data()
        self.config_adapter()
        self.files_is_exist()

        pygame.init()
        self.screen: pygame.Surface = pygame.display.set_mode(
            (0, 0), pygame.FULLSCREEN
        )
        self.leaderboard = LeaderboardManager(self.highscore_filename)

        self.score: int = 0
        self.level_rank: int = 0
        self.running: bool = True
        self.clock = pygame.time.Clock()

        self.states: Dict[GameState, Any] = {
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
            GameState.PLAYING: PlayingState(self),
            GameState.PAUSE: PauseState(self),
            GameState.GAME_OVER: EndScreenState(self, "GAME OVER", "red"),
            GameState.VICTORY: EndScreenState(self, "VICTORY!", "green"),
            GameState.LEADERBOARD: LeaderboardState(self),
        }
        self.state: GameState = GameState.MAIN_MENU

    def files_is_exist(self) -> None:
        """Check that every required asset exists and can be opened.

        The program exits with an error message if one file is missing.
        """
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
        """Copy the configuration values into attributes, with defaults."""
        self.highscore_filename: str = self.config.get(
            "highscore_filename", "leaderboard.json"
        )
        self.seed: int = self.config.get("seed", 42)
        self.points_per_pacgum: int = self.config.get("points_per_pacgum", 10)
        self.points_per_super_pacgum: int = self.config.get(
            "points_per_super_pacgum", 50
        )
        self.points_per_ghost: int = self.config.get("points_per_ghost", 200)
        self.mount_lives: int = self.config.get("lives", 3)
        self.lives: int = self.config.get("lives", 3)
        self.player_speed: float = self.config.get("player_speed", 5)
        self.ghost_speed: float = self.config.get("ghost_speed", 4)
        self.levels: List[Dict[str, int]] = self.config.get(
            "levels", [{"width": 10, "height": 10}]
        )
        self.level_max_time: int = self.config.get("level_max_time", 120)

    def change_state(self, new_state: GameState) -> None:
        """Switch to another state.

        Args:
            new_state: The state to activate.
        """
        self.state = new_state
        self.states[self.state].on_enter()

    def reset_run(self) -> None:
        """Reset the score, the lives and rebuild the first level."""
        self.level_rank = 0
        self.lives = self.mount_lives
        self.score = 0
        self.states[GameState.PLAYING].init_playing(self)

    def run(self) -> None:
        """Run the main loop until the player quits.

        Pygame is always shut down on exit, even after an error. Any
        unexpected error is printed and ends the program cleanly.
        """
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
        except KeyboardInterrupt:
            pass
        except BaseException as e:
            print(e)
            exit()
        finally:
            pygame.quit()
