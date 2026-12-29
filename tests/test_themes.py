"""Темы оформления: выбор темы и тёмная тема."""
import json
from pathlib import Path

import pygame
import pytest

from controller.app import App
from controller.settings_controller import SettingsController
from model.board import Board
from model.board_layout import BoardLayout
from model.screen_limits import ScreenLimits
from model.settings import Settings
from model.settings_store import SettingsStore
from model.translator import Translator

I18N = Path(__file__).resolve().parents[1] / "minesweeper_i18n.json"
KEYS = ("theme", "theme_classic", "theme_dark", "theme_map")
BACKGROUND = {"classic": (192, 192, 192), "dark": (26, 27, 32),
              "map": (232, 220, 192)}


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


def test_default_theme_is_dark():
    assert Settings().theme == "dark"


@pytest.mark.parametrize("direction, expected", [
    (1, ["map", "classic", "dark"]),
    (-1, ["classic", "map", "dark"]),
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
    assert Settings.from_dict(data).theme == "dark"


def test_menu_row_between_chord_and_language(limits):
    controller = SettingsController(Settings(), limits)
    rows = controller.ROWS
    assert rows[rows.index("chord") + 1:rows.index("language")] == ("theme",)
    controller.selected = rows.index("theme")
    controller.handle_event(key(pygame.K_RIGHT))
    assert controller.settings.theme == "map"
    controller.handle_event(key(pygame.K_LEFT))
    assert controller.settings.theme == "dark"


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


def background(app, theme):
    """Цвет фона игрового экрана в выбранной теме."""
    app.settings.theme = theme
    app.dispatch(key(pygame.K_RETURN))
    app.draw()
    color = tuple(app.screen.get_at((0, 0)))[:3]
    app.dispatch(key(pygame.K_ESCAPE))
    return color


def test_field_is_repainted_after_theme_change(app):
    for theme in ("classic", "dark", "map", "classic"):
        assert background(app, theme) == BACKGROUND[theme]


@pytest.mark.parametrize("size", [15, 30, 90])
@pytest.mark.parametrize("opened", [[], [(8, 8)], [(0, 0)]],
                         ids=["ready", "won", "lost"])
@pytest.mark.parametrize("theme", ["dark", "map"])
def test_flat_field_draws_in_every_state(app, theme, size, opened):
    app.settings.theme = theme
    app.dispatch(key(pygame.K_RETURN))
    game = app.controller.game
    game.board = Board.from_mines(9, 9, [(0, 0)])
    game.toggle_flag((1, 0))  # неверный флажок: виден после проигрыша
    for cell in opened:
        game.open(cell)
    layout = BoardLayout(9, 9, size, 60, 240)
    app.controller.layout = layout
    app.screen = pygame.Surface(layout.window_size)
    app.dispatch(pygame.event.Event(pygame.MOUSEMOTION, pos=(-1, -1)))
    app.draw()
    assert tuple(app.screen.get_at((0, 0)))[:3] == BACKGROUND[theme]


def closed_cell_colors(app, size):
    """Цвета внутри закрытой клетки карты, без сетки по краям."""
    app.settings.theme = "map"
    app.dispatch(key(pygame.K_RETURN))
    layout = BoardLayout(9, 9, size, 60, 240)
    app.controller.layout = layout
    app.screen = pygame.Surface(layout.window_size)
    app.draw()
    left, top, side, _ = layout.cell_rect((5, 5))
    colors = {tuple(app.screen.get_at((x, y)))
              for x in range(left + 3, left + side - 3)
              for y in range(top + 3, top + side - 3)}
    app.dispatch(key(pygame.K_ESCAPE))
    return colors


def test_map_hatching_is_off_on_small_cells(app):
    assert len(closed_cell_colors(app, 30)) > 1
    assert len(closed_cell_colors(app, 15)) == 1
