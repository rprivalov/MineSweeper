"""Тесты кликов мышью, окна итогов и записи рекорда (кейсы 7-9, 16, 17)."""
import random

import pygame
import pytest

from controller.app import App
from controller.game_controller import GameController
from model.board import Board
from model.board_layout import BoardLayout
from model.game import Game, GameState
from model.levels import Level
from model.settings import Settings

LEFT, RIGHT = 1, 3


def build(chord="left"):
    board = Board.from_mines(9, 9, [(0, 0), (2, 0)])
    game = Game(Settings(), random.Random(1), lambda: 0.0, board=board)
    layout = BoardLayout(9, 9, 30, panel_height=60, min_width=240)
    return GameController(game, layout, chord)


def centre(rect):
    x, y, width, height = rect
    return x + width // 2, y + height // 2


def key(code):
    return pygame.event.Event(pygame.KEYDOWN, key=code, mod=0)


def mouse(kind, position, button):
    return pygame.event.Event(kind, pos=position, button=button)


def press(controller, position, button):
    controller.handle_event(mouse(pygame.MOUSEBUTTONDOWN, position, button))


def release(controller, position, button):
    controller.handle_event(mouse(pygame.MOUSEBUTTONUP, position, button))


def click(controller, position, button=LEFT):
    press(controller, position, button)
    release(controller, position, button)


def opened_number(chord):
    """Открытое число (1, 1) с двумя верными флажками: 3 клика."""
    controller = build(chord)
    click(controller, centre(controller.layout.cell_rect((1, 1))))
    for cell in ((0, 0), (2, 0)):
        click(controller, centre(controller.layout.cell_rect(cell)), RIGHT)
    return controller, centre(controller.layout.cell_rect((1, 1)))


@pytest.mark.parametrize("first, second", [(LEFT, RIGHT), (RIGHT, LEFT)])
def test_two_button_chord_is_one_click(first, second):
    controller, position = opened_number("both")
    press(controller, position, first)
    press(controller, position, second)
    release(controller, position, first)
    release(controller, position, second)
    assert controller.game.board.is_open((2, 2))
    assert controller.game.clicks == 4


@pytest.mark.parametrize("button", [LEFT, RIGHT])
def test_single_button_on_number_in_both_mode_is_one_click(button):
    controller, position = opened_number("both")
    click(controller, position, button)
    assert controller.game.clicks == 4


def test_panel_smiley_and_arrows_are_not_clicks():
    controller = build()
    click(controller, (5, 5))
    click(controller, centre(controller.layout.smiley_rect))
    controller.handle_event(key(pygame.K_RIGHT))
    assert controller.game.clicks == 0


def test_click_and_enter_hide_result():
    for hide in ("mouse", "enter"):
        controller = build()
        controller.handle_event(key(pygame.K_RETURN))  # мина в (0, 0)
        assert controller.game.state == GameState.LOST
        assert not controller.result_hidden
        if hide == "mouse":
            click(controller, centre(controller.layout.cell_rect((5, 5))))
        else:
            controller.handle_event(key(pygame.K_RETURN))
        assert controller.result_hidden
        controller.handle_event(key(pygame.K_SPACE))
        assert controller.game.state == GameState.READY
        assert not controller.result_hidden


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    application = App(tmp_path, "test")
    application.prepare((1920, 1080))
    application.dispatch(key(pygame.K_RETURN))
    yield application
    pygame.quit()


def finish(app, mine):
    """Партия 9x9 с одной миной: Enter открывает клетку (0, 0)."""
    app.controller.game.board = Board.from_mines(9, 9, [mine])
    app.dispatch(pygame.event.Event(pygame.KEYUP, key=pygame.K_RETURN, mod=0))
    app.dispatch(key(pygame.K_RETURN))
    app.draw()


def test_win_saves_record_once(app, tmp_path):
    finish(app, (8, 8))
    assert app.result.won and app.new_record
    record = app.highscores.best(Level.BEGINNER)
    assert record["bbbv"] == 1
    app.dispatch(pygame.event.Event(pygame.MOUSEMOTION, pos=(1, 1)))
    app.draw()
    assert app.new_record
    assert (tmp_path / "minesweeper_highscore.json").exists()


def test_loss_is_not_saved(app, tmp_path):
    finish(app, (0, 0))
    assert not app.result.won and not app.new_record
    assert not (tmp_path / "minesweeper_highscore.json").exists()


def test_new_game_clears_result(app):
    finish(app, (0, 0))
    app.dispatch(key(pygame.K_SPACE))
    app.draw()
    assert app.result is None and not app.new_record
