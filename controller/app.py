"""Приложение: запуск pygame и переключение экранов."""
import os
import random
import sys
import time
from pathlib import Path

import pygame

from controller.action import Action
from controller.game_controller import GameController
from controller.settings_controller import SettingsController
from model.board_layout import BoardLayout
from model.display_scale import DisplayScale
from model.game import Game
from model.highscore_store import HighscoreStore
from model.result import GameResult
from model.screen_limits import ScreenLimits
from model.settings_store import SettingsStore
from model.translator import Translator
from view.game_view import GameView
from view.settings_view import SettingsView
from view.theme import Theme


class App:
    FPS = 30
    KEY_REPEAT = (300, 50)

    def __init__(self, base_dir: Path, title: str):
        self.title = title
        self.store = SettingsStore(base_dir / "minesweeper_config.json")
        self.translator = Translator(base_dir / "minesweeper_i18n.json")
        self.highscores = HighscoreStore(base_dir / "minesweeper_highscore.json")
        self._clear_result()

    def run(self) -> None:
        os.environ.setdefault("SDL_VIDEO_CENTERED", "1")
        pygame.init()
        try:
            self.prepare(pygame.display.get_desktop_sizes()[0])
            self._loop()
        finally:
            pygame.quit()

    def prepare(self, screen_size: tuple) -> None:
        """Создаёт объекты и открывает экран настроек."""
        self.limits = ScreenLimits(*screen_size)
        self.settings = self.store.load()
        self.settings.fit_to(self.limits)
        self.translator.set_language(self.settings.language)
        self.settings_view = SettingsView(self.translator)
        self.game_view = GameView(Theme(), self.translator)
        self.menu = SettingsController(self.settings, self.limits, self.settings_view)
        self.scale = DisplayScale(self.limits, self.settings_view.SIZE)
        self.rng = random.Random()
        self._open_menu()

    @property
    def in_game(self) -> bool:
        return self.controller is not self.menu

    def dispatch(self, event) -> bool:
        """Обрабатывает событие; False означает выход из программы."""
        if self.in_game and self._is_repeat(event):
            return True
        action = self.controller.handle_event(event)
        if action == Action.QUIT:
            self._save()
            return False
        if action == Action.START:
            self._open_game()
        elif action == Action.BACK:
            self._open_menu()
        if self.in_game:
            self._update_result()
        return True

    def draw(self) -> None:
        self.translator.set_language(self.settings.language)
        if self.in_game:
            shown = None if self.controller.result_hidden else self.result
            self.game_view.draw(self.screen, self.controller.game,
                                self.controller.layout, self.controller.cursor,
                                shown, self.best, self.new_record)
        else:
            self.settings_view.draw(self.screen, self.settings, self.menu.ROWS,
                                    self.menu.selected)

    def _loop(self) -> None:
        clock = pygame.time.Clock()
        while True:
            for event in pygame.event.get():
                controller = self.controller
                if not self.dispatch(event):
                    return
                if self.controller is not controller:
                    break  # остальные события относились к старому окну
            self.draw()
            pygame.display.flip()
            clock.tick(self.FPS)

    def _is_repeat(self, event) -> bool:
        """Повторяются только стрелки: Enter и пробел действуют один раз."""
        if event.type == pygame.KEYUP:
            self._keys.discard(event.key)
        elif event.type == pygame.KEYDOWN and event.key not in GameController.ARROWS:
            if event.key in self._keys:
                return True
            self._keys.add(event.key)
        return False

    def _update_result(self) -> None:
        """После конца партии один раз считает итог и записывает рекорд."""
        game = self.controller.game
        if not game.over:
            self._clear_result()
        elif self.result is None:
            level = self.settings.level
            self.result = GameResult.from_game(game)
            self.new_record = self.highscores.submit(level, self.result)
            self.best = self.highscores.best(level)
            if self.highscores.save_failed:
                print(f"Не удалось сохранить рекорд: {self.highscores.path}",
                      file=sys.stderr)

    def _clear_result(self) -> None:
        self.result = self.best = None
        self.new_record = False

    def _open_menu(self) -> None:
        self.controller = self.menu
        self.screen = self._open_window(self.settings_view.SIZE)

    def _open_game(self) -> None:
        self._save()
        settings = self.settings
        layout = BoardLayout(settings.width, settings.height,
                             self.scale.cell_size(settings),
                             self.limits.PANEL_HEIGHT, GameView.MIN_WIDTH)
        game = Game(settings, self.rng, time.monotonic)
        self.controller = GameController(game, layout, settings.chord)
        self._keys = set()
        self._clear_result()
        self.screen = self._open_window(layout.window_size)

    def _save(self) -> None:
        if not self.store.save(self.settings):
            print(f"Не удалось сохранить настройки: {self.store.path}",
                  file=sys.stderr)

    def _open_window(self, size: tuple):
        """Создаёт окно заново, чтобы оно открывалось по центру экрана."""
        pygame.display.quit()
        pygame.display.init()
        screen = pygame.display.set_mode(size)
        pygame.display.set_caption(self.title)
        pygame.key.set_repeat(*self.KEY_REPEAT)
        return screen
