"""Application entry point and pygame-ce window setup for KKTale."""

import os
from pathlib import Path

import pygame

from kktale.game import (
    GameStateError,
    Scene,
    SceneManager,
    Story,
    StoryError,
    load_story,
)
from kktale.localization import DEFAULT_LOCALE, detect_locale, ui_text
from kktale.save import DEFAULT_SLOT, SaveError, SaveManager
from kktale.ui import (
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    EndingScreen,
    GameScreen,
    TitleScreen,
)

__all__ = ["FPS", "WINDOW_TITLE", "GameApp", "create_window", "main"]

WINDOW_TITLE = "KKTale"
FPS = 60

type Screen = TitleScreen | GameScreen | EndingScreen


def default_assets_dir() -> Path:
    """Return the asset directory used by the game.

    The ``KKTALE_ASSETS_DIR`` environment variable overrides the default
    ``assets`` directory at the project root.

    Returns
    -------
    Path
        Path to the assets directory.
    """
    override = os.environ.get("KKTALE_ASSETS_DIR")
    if override:
        return Path(override)
    return Path(__file__).resolve().parents[2] / "assets"


def default_save_dir() -> Path:
    """Return the directory used for save files.

    The ``KKTALE_SAVE_DIR`` environment variable overrides the default, which
    is a ``saves`` directory in the current working directory.

    Returns
    -------
    Path
        Path to the save directory.
    """
    override = os.environ.get("KKTALE_SAVE_DIR")
    if override:
        return Path(override)
    return Path("saves")


def init_pygame() -> None:
    """Initialize the pygame display and font modules.

    Only the subsystems required by the game are initialized, avoiding audio
    device setup for this silent demo.
    """
    pygame.display.init()
    pygame.font.init()


def create_window(story: Story, locale: str = DEFAULT_LOCALE) -> pygame.Surface:
    """Create the fixed-size game window and set its caption.

    Parameters
    ----------
    story : Story
        Story whose localized title is included in the window caption.
    locale : str, optional
        Active locale code.

    Returns
    -------
    pygame.Surface
        The display surface used for rendering.
    """
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(f"{WINDOW_TITLE} - {story.title_for(locale)}")
    return screen


class GameApp:
    """Own the active screen and switch between title, game, and ending views.

    Parameters
    ----------
    story : Story
        Story definition to play.
    save_manager : SaveManager
        Persistence backend for quick-save and Continue.
    assets_dir : Path
        Directory containing ``backgrounds`` and ``sprites``.
    locale : str, optional
        Active locale code. Defaults to :func:`detect_locale`.
    """

    def __init__(
        self,
        story: Story,
        save_manager: SaveManager,
        assets_dir: Path,
        locale: str | None = None,
    ) -> None:
        """Initialize the application on the title screen."""
        self._story = story
        self._save_manager = save_manager
        self._assets_dir = assets_dir
        self._locale = locale if locale is not None else detect_locale()
        self._screen: Screen = self._make_title_screen()
        self._running = False

    @property
    def locale(self) -> str:
        """Return the active locale code.

        Returns
        -------
        str
            Active locale.
        """
        return self._locale

    @property
    def screen(self) -> Screen:
        """Return the currently active screen.

        Returns
        -------
        Screen
            The active title, game, or ending screen.
        """
        return self._screen

    def _make_title_screen(self) -> TitleScreen:
        """Create a fresh title screen wired to application actions.

        Returns
        -------
        TitleScreen
            Configured title screen.
        """
        return TitleScreen(
            self._story,
            self._save_manager,
            locale=self._locale,
            on_start=self._start_new_game,
            on_continue=self._continue_game,
            on_quit=self.quit,
            on_locale_change=self._set_locale,
        )

    def _set_locale(self, locale: str) -> None:
        """Switch the active interface language and refresh the title screen.

        Parameters
        ----------
        locale : str
            New locale code.
        """
        self._locale = locale
        if pygame.display.get_surface() is not None:
            pygame.display.set_caption(f"{WINDOW_TITLE} - {self._story.title_for(locale)}")
        if isinstance(self._screen, TitleScreen):
            self._screen = self._make_title_screen()
        elif isinstance(self._screen, GameScreen):
            self._screen.apply_locale(locale)

    def _make_game_screen(self, manager: SceneManager) -> GameScreen:
        """Create a game screen for an initialized scene manager.

        Parameters
        ----------
        manager : SceneManager
            Gameplay state machine for the playthrough.

        Returns
        -------
        GameScreen
            Configured game screen.
        """
        return GameScreen(
            manager,
            self._save_manager,
            self._assets_dir,
            locale=self._locale,
            on_title=self._show_title,
            on_ending=self._show_ending,
            on_locale_change=self._set_locale,
        )

    def _show_title(self) -> None:
        """Switch to a fresh title screen."""
        self._screen = self._make_title_screen()

    def _start_new_game(self) -> None:
        """Start a new playthrough at the story's start scene."""
        manager = SceneManager(self._story, locale=self._locale)
        manager.start_new_game()
        self._screen = self._make_game_screen(manager)

    def _continue_game(self) -> None:
        """Load the quick-save slot and switch to the game screen."""
        try:
            snapshot = self._save_manager.load(DEFAULT_SLOT)
        except SaveError as exc:
            if isinstance(self._screen, TitleScreen):
                self._screen.set_message(ui_text("could_not_load_save", self._locale, error=exc))
            return
        if snapshot is None:
            if isinstance(self._screen, TitleScreen):
                self._screen.set_message(ui_text("no_save", self._locale))
            return

        manager = SceneManager(self._story, locale=self._locale)
        try:
            manager.restore(snapshot)
        except (GameStateError, StoryError) as exc:
            if isinstance(self._screen, TitleScreen):
                self._screen.set_message(ui_text("could_not_load_save", self._locale, error=exc))
            return
        self._screen = self._make_game_screen(manager)

    def _show_ending(self, ending_scene: Scene) -> None:
        """Switch to the ending screen for a completed story.

        Parameters
        ----------
        ending_scene : Scene
            Final scene whose ending title should be displayed.
        """
        self._screen = EndingScreen(
            self._story,
            ending_scene,
            locale=self._locale,
            on_play_again=self._start_new_game,
            on_title=self._show_title,
            on_quit=self.quit,
        )

    def quit(self) -> None:
        """Request that the main loop stop after the current frame."""
        self._running = False

    def run(self, screen: pygame.Surface, clock: pygame.time.Clock) -> None:
        """Run the main event, update, and draw loop.

        Parameters
        ----------
        screen : pygame.Surface
            Display surface to draw onto.
        clock : pygame.time.Clock
            Clock used to cap the frame rate and measure elapsed time.
        """
        self._running = True
        try:
            while self._running:
                delta_time = clock.tick(FPS) / 1000.0
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self._running = False
                        break
                    self._screen.handle_event(event)
                if not self._running:
                    break
                self._screen.update(delta_time)
                self._screen.draw(screen)
                pygame.display.flip()
        finally:
            pygame.quit()


def main() -> None:
    """Load the story, open the window, and run the game.

    Raises
    ------
    SystemExit
        If the story cannot be loaded or the display cannot be initialized.
    """
    locale = detect_locale()
    try:
        story = load_story()
    except StoryError as exc:
        raise SystemExit(ui_text("could_not_load_story", locale, error=exc)) from exc

    try:
        init_pygame()
        screen = create_window(story, locale)
    except pygame.error as exc:
        pygame.quit()
        raise SystemExit(ui_text("could_not_open_window", locale, error=exc)) from exc

    clock = pygame.time.Clock()
    app = GameApp(
        story,
        SaveManager(default_save_dir()),
        default_assets_dir(),
        locale=locale,
    )
    app.run(screen, clock)


if __name__ == "__main__":
    main()
