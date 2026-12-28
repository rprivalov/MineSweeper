"""Приложение: запуск pygame и переключение экранов."""
import os
from pathlib import Path

import pygame

from controller.game_controller import GameController
from controller.settings_controller import SettingsController
from model.display_scale import DisplayScale
from model.screen_limits import ScreenLimits
from model.settings_store import SettingsStore
from model.translator import Translator
from view.game_view import GameView
from view.settings_view import SettingsView


class App:
    FPS = 30
    KEY_REPEAT = (300, 50)

    def __init__(self, base_dir: Path, title: str):
        self.title = title
        self.store = SettingsStore(base_dir / "minesweeper_config.json")
        self.translator = Translator(base_dir / "minesweeper_i18n.json")

    def run(self) -> None:
        os.environ.setdefault("SDL_VIDEO_CENTERED", "1")
        pygame.init()
        try:
            self._loop()
        finally:
            pygame.quit()

    def _loop(self) -> None:
        limits = ScreenLimits(*pygame.display.get_desktop_sizes()[0])
        settings = self.store.load()
        settings.fit_to(limits)
        settings_view = SettingsView(self.translator)
        game_view = GameView(self.translator, limits.PANEL_HEIGHT)
        menu = SettingsController(settings, limits, settings_view)
        game = GameController()
        scale = DisplayScale(limits, settings_view.SIZE)
        cell = settings.cell_size
        clock = pygame.time.Clock()
        screen = self._open_window(settings_view.SIZE, repeat=True)
        in_game = False
        while True:
            for event in pygame.event.get():
                action = (game if in_game else menu).handle_event(event)
                if action == menu.QUIT:
                    self.store.save(settings)
                    return
                if action == menu.START:
                    self.store.save(settings)
                    cell = scale.cell_size(settings)
                    screen = self._open_window(
                        game_view.window_size(settings, cell))
                    in_game = True
                    break
                if action == game.BACK:
                    screen = self._open_window(settings_view.SIZE, repeat=True)
                    in_game = False
                    break
            self.translator.set_language(settings.language)
            if in_game:
                game_view.draw(screen, settings, cell)
            else:
                settings_view.draw(screen, settings, menu.ROWS, menu.selected)
            pygame.display.flip()
            clock.tick(self.FPS)

    def _open_window(self, size: tuple, repeat: bool = False):
        """Создаёт окно заново, чтобы оно открывалось по центру экрана."""
        pygame.display.quit()
        pygame.display.init()
        screen = pygame.display.set_mode(size)
        pygame.display.set_caption(self.title)
        if repeat:
            pygame.key.set_repeat(*self.KEY_REPEAT)
        else:
            pygame.key.set_repeat()
        return screen
