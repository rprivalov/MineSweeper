"""Темы оформления, этап 1: выбор темы (кейсы 1-7)."""
import json
from pathlib import Path

import pygame
import pytest

from controller.app import App
from controller.settings_controller import SettingsController
from model.screen_limits import ScreenLimits
from model.settings import Settings
from model.settings_store import SettingsStore
from model.translator import Translator

I18N = Path(__file__).resolve().parents[1] / "minesweeper_i18n.json"
KEYS = ("theme", "theme_classic", "theme_dark", "theme_map")


@pytest.fixture
def limits():
    return ScreenLimits(1920, 1080)


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    application = App(tmp_path, "test")
    application.prepare((1920, 1080))
    yield application
    pygame.quit()


def key(code):
    return pygame.event.Event(pygame.KEYDOWN, key=code, mod=0)


def test_default_theme_is_classic():
    assert Settings().theme == "classic"


@pytest.mark.parametrize("direction, expected", [
    (1, ["dark", "map", "classic"]),
    (-1, ["map", "dark", "classic"]),
])
def test_theme_cycles(limits, direction, expected):
    settings, seen = Settings(), []
    for _ in range(3):
        settings.change("theme", direction, limits)
        seen.append(settings.theme)
    assert seen == expected


@pytest.mark.parametrize("theme", ["classic", "dark", "map"])
def test_theme_is_saved_and_loaded(tmp_path, theme):
    store = SettingsStore(tmp_path / "config.json")
    store.save(Settings(theme=theme))
    saved = json.loads(store.path.read_text(encoding="utf-8"))
    assert saved["theme"] == theme
    assert store.load().theme == theme


@pytest.mark.parametrize("data", [
    {}, {"theme": "neon"}, {"theme": 1}, {"theme": None},
])
def test_wrong_or_missing_theme_is_default(data):
    assert Settings.from_dict(data).theme == "classic"


def test_menu_row_between_chord_and_language(limits):
    controller = SettingsController(Settings(), limits)
    rows = controller.ROWS
    assert rows[rows.index("chord") + 1:rows.index("language")] == ("theme",)
    controller.selected = rows.index("theme")
    controller.handle_event(key(pygame.K_RIGHT))
    assert controller.settings.theme == "dark"
    controller.handle_event(key(pygame.K_LEFT))
    assert controller.settings.theme == "classic"


@pytest.mark.parametrize("language", Settings.LANGUAGES)
def test_theme_names_are_translated(language):
    texts = json.loads(I18N.read_text(encoding="utf-8"))[language]
    translator = Translator(I18N, language)
    for name in KEYS:
        assert texts.get(name)
        assert translator.tr(name) != name


def test_bigger_settings_window_enlarges_beginner_cell(app):
    assert app.screen.get_size() == (640, 564)
    app.dispatch(key(pygame.K_RETURN))
    assert app.controller.layout.cell_size == 56


@pytest.mark.parametrize("theme", ["classic", "dark", "map"])
def test_every_theme_draws_menu_and_game(app, theme):
    app.settings.theme = theme
    app.draw()
    app.dispatch(key(pygame.K_RETURN))
    app.draw()
    app.dispatch(key(pygame.K_ESCAPE))
    app.draw()
    assert app.settings.theme == theme
