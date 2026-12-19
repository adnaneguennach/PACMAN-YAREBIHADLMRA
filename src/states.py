"""Game states: menus, text screens, gameplay, pause and end screens."""

from enum import Enum
from typing import TYPE_CHECKING, Dict, List

import pygame
from mazegenerator import MazeGenerator

from src.ghost import Ghost
from src.maze import EAST, NORTH, SOUTH, WEST, Maze
from src.player import Player
from src.tools import Tools

if TYPE_CHECKING:
    from src.game_engine import GameEngine

FPS = 60
CELL_SIZE = 40
GHOST_COLORS = ("red", "pink", "blue", "orange")

KEY_TO_DIRECTION: Dict[int, int] = {
    pygame.K_UP: NORTH, pygame.K_w: NORTH,
    pygame.K_RIGHT: EAST, pygame.K_d: EAST,
    pygame.K_DOWN: SOUTH, pygame.K_s: SOUTH,
    pygame.K_LEFT: WEST, pygame.K_a: WEST,
}


class GameState(Enum):
    """Identifiers of the states the game can be in."""

    MAIN_MENU = 1
    CREDITS = 2
    INSTRUCTIONS = 3
    CHEAT_MODE = 4
    PLAYING = 5
    PAUSE = 6
    GAME_OVER = 7
    VICTORY = 8
    LEADERBOARD = 9


class BaseState:
    """Base class of every game state.

    Attributes:
        game: The game engine owning the state.
    """

    def __init__(self, game: "GameEngine") -> None:
        """Store the game engine.

        Args:
            game: The game engine owning the state.
        """
        self.game = game

    def on_enter(self) -> None:
        """Run when the game switches to this state."""
        pass

    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle one pygame event.

        Args:
            event: The event to handle.
        """
        pass

    def update(self, deltatime: float) -> None:
        """Update the state logic.

        Args:
            deltatime: Time elapsed since the last frame, in seconds.
        """
        pass

    def draw(self, deltatime: float) -> None:
        """Draw the state on the screen.

        Args:
            deltatime: Time elapsed since the last frame, in seconds.
        """
        pass


class MainMenuState(BaseState):
    """The main menu.

    Attributes:
        options: Labels of the menu entries.
        index: Index of the selected entry.
    """

    def __init__(self, game: "GameEngine") -> None:
        """Create the menu.

        Args:
            game: The game engine owning the state.
        """
        super().__init__(game)
        self.options: List[str] = [
            "Start",
            "Credits",
            "Instructions",
            "Leaderboard",
            "Cheat Mode",
            "Quit",
        ]
        self.index: int = 0

    def on_enter(self) -> None:
        """Select the first entry when the menu is shown."""
        self.index = 0

    def handle_event(self, event: pygame.event.Event) -> None:
        """Move in the menu and trigger the selected entry.

        Args:
            event: The event to handle.
        """
        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_UP, pygame.K_w):
            self.index = (self.index - 1) % len(self.options)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.index = (self.index + 1) % len(self.options)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            choice = self.options[self.index]
            if choice == "Start":
                self.game.reset_run()
                self.game.change_state(GameState.PLAYING)
            elif choice == "Credits":
                self.game.change_state(GameState.CREDITS)
            elif choice == "Instructions":
                self.game.change_state(GameState.INSTRUCTIONS)
            elif choice == "Leaderboard":
                self.game.change_state(GameState.LEADERBOARD)
            elif choice == "Cheat Mode":
                self.game.change_state(GameState.CHEAT_MODE)
            elif choice == "Quit":
                self.game.running = False

    def draw(self, deltatime: float) -> None:
        """Draw the title and the menu entries.

        Args:
            deltatime: Time elapsed since the last frame, in seconds.
        """
        screen = self.game.screen
        screen.fill("black")
        w, h = screen.get_size()
        f_title = pygame.font.SysFont(None, 64)
        f_item = pygame.font.SysFont(None, 36)

        title = f_title.render("PAC-MAN", True, "yellow")
        screen.blit(title, title.get_rect(center=(w // 2, 100)))

        for i, option in enumerate(self.options):
            selected = (i == self.index)
            color = "yellow" if selected else "white"
            surf = f_item.render(option, True, color)
            screen.blit(surf, surf.get_rect(center=(w // 2, 220 + i * 50)))


class TextScreenState(BaseState):
    """A static screen showing a title and some lines of text.

    Attributes:
        title: Title of the screen.
        lines: Lines of text displayed under the title.
    """

    def __init__(
        self, game: "GameEngine", title: str, lines: List[str]
    ) -> None:
        """Create the screen.

        Args:
            game: The game engine owning the state.
            title: Title of the screen.
            lines: Lines of text displayed under the title.
        """
        super().__init__(game)
        self.title = title
        self.lines = lines

    def handle_event(self, event: pygame.event.Event) -> None:
        """Go back to the main menu on ESC or BACKSPACE.

        Args:
            event: The event to handle.
        """
        if event.type != pygame.KEYDOWN:
            return
        elif event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.game.change_state(GameState.MAIN_MENU)

    def draw(self, deltatime: float) -> None:
        """Draw the title and the lines of text.

        Args:
            deltatime: Time elapsed since the last frame, in seconds.
        """
        screen = self.game.screen
        screen.fill("black")
        f_title = pygame.font.SysFont(None, 48)
        f_line = pygame.font.SysFont(None, 30)

        screen.blit(f_title.render(self.title, True, "cyan"), (60, 50))
        for i, line in enumerate(self.lines):
            y = 130 + i * 40
            screen.blit(f_line.render(line, True, "white"), (60, y))


class LeaderboardState(BaseState):
    """The screen listing the best scores."""

    def handle_event(self, event: pygame.event.Event) -> None:
        """Go back to the main menu on ESC or BACKSPACE.

        Args:
            event: The event to handle.
        """
        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.game.change_state(GameState.MAIN_MENU)

    def draw(self, deltatime: float) -> None:
        """Draw the ten best scores.

        Args:
            deltatime: Time elapsed since the last frame, in seconds.
        """
        screen = self.game.screen
        screen.fill("black")
        w, h = screen.get_size()
        f_title = pygame.font.SysFont(None, 64)
        f_item = pygame.font.SysFont(None, 36)
        f_hint = pygame.font.SysFont(None, 28)

        title = f_title.render("LEADERBOARD", True, "yellow")
        screen.blit(title, title.get_rect(center=(w // 2, 100)))

        entries = self.game.leaderboard.entries
        if not entries:
            empty = f_item.render("No scores yet", True, "white")
            screen.blit(empty, empty.get_rect(center=(w // 2, 220)))
        else:
            for i, entry in enumerate(entries[:10], start=1):
                color = "yellow" if i == 1 else "white"
                line = f"{i}. {entry['name']} - {entry['score']}"
                surf = f_item.render(line, True, color)
                screen.blit(
                    surf, surf.get_rect(center=(w // 2, 170 + i * 40))
                )

        hint = f_hint.render("ESC / BACKSPACE: Back to menu", True, "gray")
        screen.blit(hint, hint.get_rect(center=(w // 2, h - 60)))


class PauseState(BaseState):
    """The pause screen, drawn over the frozen game."""

    def handle_event(self, event: pygame.event.Event) -> None:
        """Resume with P or ESC, go back to the menu with M.

        Args:
            event: The event to handle.
        """
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_p, pygame.K_ESCAPE):
                self.game.change_state(GameState.PLAYING)
            elif event.key == pygame.K_m:
                self.game.change_state(GameState.MAIN_MENU)

    def draw(self, deltatime: float) -> None:
        """Draw the game and the pause message over it.

        Args:
            deltatime: Time elapsed since the last frame, in seconds.
        """
        self.game.states[GameState.PLAYING].draw(0)
        font = pygame.font.SysFont(None, 56)
        w, h = self.game.screen.get_size()
        surf = font.render("PAUSED - P: Resume | M: Menu", True, "yellow")
        self.game.screen.blit(surf, surf.get_rect(center=(w // 2, h // 2)))


class EndScreenState:
    """Game over / victory screen where the player enters a name.

    Attributes:
        engine: The game engine owning the state.
        title: Title displayed at the top of the screen.
        color: Colour of the title.
        name: Name typed by the player.
        saved: True once the score has been saved.
    """

    def __init__(self, engine: "GameEngine", title: str, color: str) -> None:
        """Create the screen.

        Args:
            engine: The game engine owning the state.
            title: Title displayed at the top of the screen.
            color: Colour of the title.
        """
        self.engine = engine
        self.title = title
        self.color = color
        self.font_lg = pygame.font.SysFont("arial", 56, bold=True)
        self.font_md = pygame.font.SysFont("arial", 32)
        self.font_sm = pygame.font.SysFont("arial", 24)
        self.name = ""
        self.saved = False

    def on_enter(self) -> None:
        """Reset the typed name when the screen is shown."""
        self.name = ""
        self.saved = False

    def handle_event(self, event: pygame.event.Event) -> None:
        """Edit the name, save the score, then restart or go to the menu.

        Args:
            event: The event to handle.
        """
        if event.type != pygame.KEYDOWN:
            return

        if not self.saved:
            if event.key == pygame.K_BACKSPACE:
                self.name = self.name[:-1]
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.engine.leaderboard.add_score(
                    self.name, self.engine.score
                )
                self.saved = True
            elif event.unicode.isprintable() and len(self.name) < 12:
                self.name += event.unicode
        else:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.engine.reset_run()
                self.engine.change_state(GameState.PLAYING)
            elif event.key == pygame.K_ESCAPE:
                self.engine.change_state(GameState.MAIN_MENU)

    def update(self, dt: float) -> None:
        """Do nothing: this screen has no logic to update.

        Args:
            dt: Time elapsed since the last frame, in seconds.
        """
        pass

    def draw(self, dt: float) -> None:
        """Draw the title, the score and the name prompt or top scores.

        Args:
            dt: Time elapsed since the last frame, in seconds.
        """
        screen = self.engine.screen
        w, h = screen.get_size()
        screen.fill((15, 15, 25))

        title_surf = self.font_lg.render(self.title, True, self.color)
        score_surf = self.font_md.render(
            f"Score: {self.engine.score}", True, (255, 255, 255)
        )
        screen.blit(title_surf, title_surf.get_rect(center=(w // 2, h // 6)))
        screen.blit(
            score_surf, score_surf.get_rect(center=(w // 2, h // 6 + 65))
        )

        if not self.saved:
            prompt = self.font_sm.render(
                "Enter your name and press ENTER:", True, (200, 200, 200)
            )
            screen.blit(prompt, prompt.get_rect(center=(w // 2, h // 2 - 40)))

            box = pygame.Rect(0, 0, 320, 50)
            box.center = (w // 2, h // 2 + 10)
            pygame.draw.rect(screen, (255, 255, 255), box, 2, border_radius=6)

            name_surf = self.font_md.render(
                self.name + "|", True, (255, 220, 0)
            )
            screen.blit(name_surf, name_surf.get_rect(center=box.center))
        else:
            header = self.font_md.render("TOP SCORES", True, (255, 220, 0))
            screen.blit(header, header.get_rect(center=(w // 2, h // 3 + 20)))

            for i, entry in enumerate(
                self.engine.leaderboard.entries[:5], start=1
            ):
                line = f"{i}. {entry['name']} - {entry['score']}"
                row = self.font_sm.render(line, True, (255, 255, 255))
                screen.blit(
                    row, row.get_rect(center=(w // 2, h // 3 + 55 + i * 34))
                )

            hint = self.font_sm.render(
                "ENTER: Play Again  |  ESC: Main Menu", True, (170, 170, 170)
            )
            screen.blit(hint, hint.get_rect(center=(w // 2, h - 70)))


class PlayingState(BaseState):
    """The gameplay state: maze, player and ghosts.

    Attributes:
        time: Time elapsed in the current level, in seconds.
        maze: Maze of the current level.
        player: The player.
        ghosts: The four ghosts.
    """

    def __init__(self, game: "GameEngine") -> None:
        """Create the state and build the first level.

        Args:
            game: The game engine owning the state.
        """
        super().__init__(game)
        self.init_playing(game)

    def init_playing(self, game: "GameEngine") -> None:
        """Generate the maze of the current level and place the entities.

        Args:
            game: The game engine (levels, seed and screen come from it).
        """
        self.time: float = 0
        level = game.levels[game.level_rank]

        if game.level_rank == 0:
            walls = MazeGenerator(
                size=(level["width"], level["height"]),
                perfect=False,
                seed=game.seed,
            ).maze
        else:
            walls = MazeGenerator(
                size=(level["width"], level["height"]), perfect=False
            ).maze
        self.maze = Maze(walls, CELL_SIZE, game.screen.get_size())
        self.revive_player()

    def revive_player(self) -> None:
        """Put the player and the ghosts back on their starting cells."""
        px, py = self.maze.center
        self.player = Player(px, py, self.game.player_speed, self.maze)
        self.ghosts: List[Ghost] = [
            Ghost(x, y, self.game.ghost_speed, self.maze)
            for x, y in self.maze.corners
        ]

    def check_win(self) -> bool:
        """Tell whether every pellet of the level has been eaten.

        Returns:
            True if no pacgum and no super pacgum is left.
        """
        if self.maze is None:
            return False
        total = self.maze.width * self.maze.height
        super_zero = sum(row.count(0) for row in self.maze.super_pacgums)
        pac_zero = sum(row.count(0) for row in self.maze.pacgums)
        return super_zero == total and pac_zero == total

    def _next_level_or_win(self, game: "GameEngine") -> None:
        """Start the next level, or win if it was the last one.

        Args:
            game: The game engine.
        """
        if game.level_rank < len(game.config["levels"]) - 1:
            game.level_rank += 1
            self.init_playing(game)
        else:
            game.change_state(GameState.VICTORY)

    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle movement keys, pause, menu and cheat keys.

        Args:
            event: The event to handle.
        """
        if event.type != pygame.KEYDOWN:
            return
        game = self.game
        if event.key == pygame.K_p:
            game.change_state(GameState.PAUSE)
        elif event.key == pygame.K_ESCAPE:
            game.change_state(GameState.MAIN_MENU)
        elif event.key in KEY_TO_DIRECTION:
            self.player.next_dir = KEY_TO_DIRECTION[event.key]
        elif event.key == pygame.K_i:
            self.player.invesible = not self.player.invesible
        elif event.key == pygame.K_k:
            self.player.speed += 1
        elif event.key == pygame.K_l:
            self.player.speed = max(1, self.player.speed - 1)
        elif event.key == pygame.K_n:
            self._next_level_or_win(game)

    def _update_ghost(
        self,
        deltatime: float,
        ghost: Ghost,
        player: Player,
        game: "GameEngine",
    ) -> None:
        """Update one ghost: collisions, movement and power-up timers.

        Args:
            deltatime: Time elapsed since the last frame, in seconds.
            ghost: The ghost to update.
            player: The player.
            game: The game engine.
        """
        Tools.check_player_in_zone(ghost, player)

        if ghost.eaten:
            ghost.to_start_and_freez(deltatime)
            ghost.dead_timer += deltatime
            if ghost.dead_timer >= 6:
                ghost.revive()

        elif Tools._touching_player(ghost, player):
            if player.invesible:
                pass
            elif player.power:
                game.score += game.points_per_ghost
                ghost.eaten = True
                return
            elif game.lives > 1:
                game.lives -= 1
                self.revive_player()
                return
            else:
                game.change_state(GameState.GAME_OVER)
                return

        if not ghost.eaten:
            if ghost.player_detectet_in_zone:
                if player.power:
                    ghost.running(deltatime, player, game)
                else:
                    ghost.chassing(deltatime, player)
            else:
                ghost.random_move(deltatime)

        if player.power:
            ghost.timer1 += deltatime
            ghost.timer2 += deltatime
            if ghost.timer2 >= 4.5:
                ghost.timer2 = 0.0
                ghost.start_to_return = True
            if ghost.timer1 >= 6:
                ghost.timer1 = 0.0
                player.power = False
        else:
            ghost.start_to_return = False
            ghost.timer1 = 0.0
            ghost.timer2 = 0.0

    def update(self, deltatime: float) -> None:
        """Update the player, the ghosts and check for a win.

        Args:
            deltatime: Time elapsed since the last frame, in seconds.
        """
        self.player.update(deltatime, self.game, self.ghosts)
        for ghost in self.ghosts:
            self._update_ghost(deltatime, ghost, self.player, self.game)
            if self.game.state != GameState.PLAYING:
                return
        if self.check_win():
            self._next_level_or_win(self.game)

    def draw(self, deltatime: float) -> None:
        """Draw the HUD, the maze, the player and the ghosts.

        The game is over when the level time limit is reached. The program
        exits with a message if a sprite cannot be loaded.

        Args:
            deltatime: Time elapsed since the last frame, in seconds.
        """
        self.game.screen.fill("black")
        self.maze._render_hud(
            self.game.screen,
            self.game.score,
            self.game.lives,
            self.game.level_rank,
            self.time,
            self.game.level_max_time,
        )
        self.maze.draw(self.game.screen)
        self.time += deltatime
        if self.time >= self.game.level_max_time:
            self.game.change_state(GameState.GAME_OVER)
            return
        try:
            self.player.draw(self.game.screen, deltatime)
            for ghost, color in zip(self.ghosts, GHOST_COLORS):
                ghost.draw(
                    self.game.screen,
                    f"assets/ghost_images/{color}.png",
                    self.player,
                )
        except (FileNotFoundError, pygame.error) as e:
            print(e)
            exit()
