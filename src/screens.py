"""The simple screens: menu, text pages, leaderboard, pause, game end."""

from typing import TYPE_CHECKING, List

import pygame

from src.drawing import draw_centered, draw_left, get_font
from src.states import MAX_NAME_LENGTH, BaseState, GameState

if TYPE_CHECKING:
    from src.game_engine import GameEngine

# ---- sizes of the texts ----
BIG_TITLE = 64
MEDIUM_TEXT = 36
SMALL_TEXT = 28

# ---- main menu layout (pixels from the top of the screen) ----
MENU_TITLE_Y = 100
MENU_FIRST_ENTRY_Y = 220
MENU_ENTRY_GAP = 50

# ---- text pages (credits, instructions, cheat mode) ----
PAGE_LEFT = 60
PAGE_TITLE_Y = 50
PAGE_FIRST_LINE_Y = 130
PAGE_LINE_GAP = 40

# ---- leaderboard ----
LEADERBOARD_TITLE_Y = 100
LEADERBOARD_FIRST_ROW_Y = 170  # row number 1 is drawn 40 px below this
LEADERBOARD_ROW_GAP = 40
LEADERBOARD_ROWS = 10

# ---- game over / victory ----
END_BACKGROUND = (15, 15, 25)
END_BOX_SIZE = (320, 50)
END_TOP_SCORES = 5


class MainMenuState(BaseState):
    """The main menu."""

    def __init__(self, game: "GameEngine") -> None:
        """Create the menu entries."""
        super().__init__(game)
        self.options = [
            "Start", "Credits", "Instructions",
            "Leaderboard", "Cheat Mode", "Quit",
        ]
        self.index = 0

    def on_enter(self) -> None:
        """Select the first entry."""
        self.index = 0

    def handle_event(self, event: pygame.event.Event) -> None:
        """Move the cursor and run the selected entry."""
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
        """Draw the title and the entries (the selected one in yellow)."""
        screen = self.game.screen
        screen.fill("black")
        middle = screen.get_width() // 2

        draw_centered(screen, get_font(BIG_TITLE), "PAC-MAN", "yellow",
                      middle, MENU_TITLE_Y)
        for i, option in enumerate(self.options):
            color = "yellow" if i == self.index else "white"
            y = MENU_FIRST_ENTRY_Y + i * MENU_ENTRY_GAP
            draw_centered(screen, get_font(MEDIUM_TEXT), option, color,
                          middle, y)


class TextScreenState(BaseState):
    """A page that only shows a title and some lines of text."""

    def __init__(
        self, game: "GameEngine", title: str, lines: List[str]
    ) -> None:
        """Store the text to display."""
        super().__init__(game)
        self.title = title
        self.lines = lines

    def handle_event(self, event: pygame.event.Event) -> None:
        """Go back to the main menu on ESC or BACKSPACE."""
        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.game.change_state(GameState.MAIN_MENU)

    def draw(self, deltatime: float) -> None:
        """Draw the title, then one line of text under the other."""
        screen = self.game.screen
        screen.fill("black")

        draw_left(screen, get_font(48), self.title, "cyan",
                  PAGE_LEFT, PAGE_TITLE_Y)
        for i, line in enumerate(self.lines):
            y = PAGE_FIRST_LINE_Y + i * PAGE_LINE_GAP
            draw_left(screen, get_font(30), line, "white", PAGE_LEFT, y)


class LeaderboardState(BaseState):
    """The top-10 highscores screen."""

    def handle_event(self, event: pygame.event.Event) -> None:
        """Go back to the main menu on ESC or BACKSPACE."""
        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.game.change_state(GameState.MAIN_MENU)

    def draw(self, deltatime: float) -> None:
        """Draw the best scores (the first one in yellow)."""
        screen = self.game.screen
        screen.fill("black")
        width, height = screen.get_size()
        middle = width // 2

        draw_centered(screen, get_font(BIG_TITLE), "LEADERBOARD", "yellow",
                      middle, LEADERBOARD_TITLE_Y)

        entries = self.game.leaderboard.entries
        if not entries:
            draw_centered(screen, get_font(MEDIUM_TEXT), "No scores yet",
                          "white", middle, 220)
        for i, entry in enumerate(entries[:LEADERBOARD_ROWS], start=1):
            color = "yellow" if i == 1 else "white"
            line = f"{i}. {entry['name']} - {entry['score']}"
            y = LEADERBOARD_FIRST_ROW_Y + i * LEADERBOARD_ROW_GAP
            draw_centered(screen, get_font(MEDIUM_TEXT), line, color,
                          middle, y)

        draw_centered(screen, get_font(SMALL_TEXT),
                      "ESC / BACKSPACE: Back to menu", "gray",
                      middle, height - 60)


class PauseState(BaseState):
    """The pause screen drawn over the frozen game."""

    def handle_event(self, event: pygame.event.Event) -> None:
        """Resume with P/ESC or go back to the menu with M."""
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_p, pygame.K_ESCAPE):
                self.game.change_state(GameState.PLAYING)
            elif event.key == pygame.K_m:
                self.game.change_state(GameState.MAIN_MENU)

    def draw(self, deltatime: float) -> None:
        """Draw the frozen game and the pause message on top."""
        self.game.states[GameState.PLAYING].draw(0)
        width, height = self.game.screen.get_size()
        draw_centered(self.game.screen, get_font(56),
                      "PAUSED - P: Resume | M: Menu", "yellow",
                      width // 2, height // 2)


class EndScreenState(BaseState):
    """Game-over / victory screen with the highscore name entry."""

    def __init__(self, game: "GameEngine", title: str, color: str) -> None:
        """Prepare fonts and the name entry."""
        super().__init__(game)
        self.title = title
        self.color = color
        self.font_big = pygame.font.SysFont("arial", 56, bold=True)
        self.font_medium = pygame.font.SysFont("arial", 32)
        self.font_small = pygame.font.SysFont("arial", 24)
        self.name = ""
        self.saved = False

    def on_enter(self) -> None:
        """Clear the name entry."""
        self.name = ""
        self.saved = False

    def handle_event(self, event: pygame.event.Event) -> None:
        """Type the name, save it, then offer to play again."""
        if event.type != pygame.KEYDOWN:
            return

        if not self.saved:
            if event.key == pygame.K_BACKSPACE:
                self.name = self.name[:-1]
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.game.leaderboard.add_score(self.name, self.game.score)
                self.saved = True
            # --- ADDED: only letters, digits and spaces, max 10 chars ---
            elif (
                event.unicode.isascii()
                and (event.unicode.isalnum() or event.unicode == " ")
                and len(self.name) < MAX_NAME_LENGTH
            ):
                self.name += event.unicode
            # --- END ADDED ---
        else:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.game.reset_run()
                self.game.change_state(GameState.PLAYING)
            elif event.key == pygame.K_ESCAPE:
                self.game.change_state(GameState.MAIN_MENU)

    def draw(self, deltatime: float) -> None:
        """Draw the title and score, then the name entry or the top scores."""
        screen = self.game.screen
        width, height = screen.get_size()
        middle = width // 2
        screen.fill(END_BACKGROUND)

        draw_centered(screen, self.font_big, self.title, self.color,
                      middle, height // 6)
        draw_centered(screen, self.font_medium, f"Score: {self.game.score}",
                      (255, 255, 255), middle, height // 6 + 65)

        if not self.saved:
            self._draw_name_entry(screen, middle, height)
        else:
            self._draw_top_scores(screen, middle, height)

    def _draw_name_entry(
        self, screen: pygame.Surface, middle: int, height: int
    ) -> None:
        """Ask for a name, with a white box around what is typed."""
        draw_centered(screen, self.font_small,
                      "Enter your name and press ENTER:", (200, 200, 200),
                      middle, height // 2 - 40)

        box = pygame.Rect(0, 0, *END_BOX_SIZE)
        box.center = (middle, height // 2 + 10)
        pygame.draw.rect(screen, (255, 255, 255), box, 2, border_radius=6)
        draw_centered(screen, self.font_medium, self.name + "|",
                      (255, 220, 0), box.centerx, box.centery)

    def _draw_top_scores(
        self, screen: pygame.Surface, middle: int, height: int
    ) -> None:
        """Show the best scores and what to press next."""
        draw_centered(screen, self.font_medium, "TOP SCORES", (255, 220, 0),
                      middle, height // 3 + 20)
        entries = self.game.leaderboard.entries
        for i, entry in enumerate(entries[:END_TOP_SCORES], start=1):
            line = f"{i}. {entry['name']} - {entry['score']}"
            draw_centered(screen, self.font_small, line, (255, 255, 255),
                          middle, height // 3 + 55 + i * 34)

        draw_centered(screen, self.font_small,
                      "ENTER: Play Again  |  ESC: Main Menu", (170, 170, 170),
                      middle, height - 70)
