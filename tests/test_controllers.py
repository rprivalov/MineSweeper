"""Тесты контроллеров и границ MVC (кейсы 15-17)."""
import ast
from pathlib import Path

import pygame
import pytest

from controller.game_controller import GameController
from controller.settings_controller import SettingsController
from model.screen_limits import ScreenLimits
from model.settings import Settings

ROOT = Path(__file__).resolve().parents[1]


def key(code, mod=0):
    return pygame.event.Event(pygame.KEYDOWN, key=code, mod=mod)


@pytest.fixture
def controller():
    return SettingsController(Settings(), ScreenLimits(1920, 1080))


def test_selection_wraps(controller):
    controller.handle_event(key(pygame.K_UP))
    assert controller.selected == len(controller.ROWS) - 1
    controller.handle_event(key(pygame.K_DOWN))
    assert controller.selected == 0


def test_arrows_change_value(controller):
    controller.handle_event(key(pygame.K_DOWN))
    controller.handle_event(key(pygame.K_RIGHT))
    assert controller.settings.cell_size == 35
    controller.handle_event(key(pygame.K_LEFT, pygame.KMOD_LSHIFT))
    assert controller.settings.cell_size == 15


def test_enter_starts_and_escape_quits(controller):
    assert controller.handle_event(key(pygame.K_RETURN)) == controller.START
    assert controller.handle_event(key(pygame.K_KP_ENTER)) == controller.START
    assert controller.handle_event(key(pygame.K_ESCAPE)) == controller.QUIT


def test_escape_in_game_goes_back():
    game = GameController()
    assert game.handle_event(key(pygame.K_ESCAPE)) == game.BACK
    assert game.handle_event(pygame.event.Event(pygame.QUIT)) == game.QUIT


def test_model_does_not_depend_on_ui():
    files = list((ROOT / "model").glob("*.py"))
    assert files
    for path in files:
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            else:
                continue
            for name in names:
                assert name.split(".")[0] not in {"pygame", "view", "controller"}
