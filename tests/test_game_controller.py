"""Тесты управления игрой (кейсы 17-20)."""
import random

import pygame
import pytest

from controller.action import Action
from controller.game_controller import GameController
from model.board import Board
from model.board_layout import BoardLayout
from model.game import Game, GameState
from model.settings import Settings

LEFT, RIGHT = 1, 3


def build(chord="left"):
    board = Board.from_mines(9, 9, [(0, 0), (2, 0)])
    game = Game(Settings(), random.Random(1), lambda: 0.0, board=board)
    layout = BoardLayout(9, 9, 30, panel_height=60, min_width=240)
    return GameController(game, layout, chord)


def centre(controller, cell):
    x, y, width, height = controller.layout.cell_rect(cell)
    return x + width // 2, y + height // 2


def key(controller, code):
    return controller.handle_event(
        pygame.event.Event(pygame.KEYDOWN, key=code, mod=0))


def down(controller, pos, button):
    controller.handle_event(
        pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=button))


def up(controller, pos, button):
    controller.handle_event(
        pygame.event.Event(pygame.MOUSEBUTTONUP, pos=pos, button=button))


def click(controller, cell, button=LEFT):
    down(controller, centre(controller, cell), button)
    up(controller, centre(controller, cell), button)


def test_arrows_stop_at_edges():
    controller = build()
    key(controller, pygame.K_LEFT)
    key(controller, pygame.K_UP)
    assert controller.cursor == (0, 0)
    for _ in range(20):
        key(controller, pygame.K_RIGHT)
        key(controller, pygame.K_DOWN)
    assert controller.cursor == (8, 8)


@pytest.mark.parametrize("code", [pygame.K_RETURN, pygame.K_KP_ENTER])
def test_enter_opens(code):
    controller = build()
    key(controller, pygame.K_DOWN)
    key(controller, code)
    assert controller.game.board.is_open((0, 1))


def test_escape_and_quit():
    controller = build()
    assert key(controller, pygame.K_ESCAPE) == Action.BACK
    assert controller.handle_event(
        pygame.event.Event(pygame.QUIT)) == Action.QUIT


def test_space_flags_then_restarts():
    controller = build()
    key(controller, pygame.K_SPACE)
    assert controller.game.board.is_flagged((0, 0))
    key(controller, pygame.K_SPACE)
    key(controller, pygame.K_RETURN)
    assert controller.game.state == GameState.LOST
    key(controller, pygame.K_SPACE)
    assert controller.game.state == GameState.READY


def test_mouse_moves_cursor_and_clicks():
    controller = build()
    controller.handle_event(pygame.event.Event(
        pygame.MOUSEMOTION, pos=centre(controller, (3, 4))))
    assert controller.cursor == (3, 4)
    down(controller, centre(controller, (5, 5)), RIGHT)
    assert controller.game.board.is_flagged((5, 5))
    down(controller, centre(controller, (1, 1)), LEFT)
    assert not controller.game.board.is_open((1, 1))
    up(controller, centre(controller, (1, 1)), LEFT)
    assert controller.game.board.is_open((1, 1))


def test_release_without_press_is_ignored():
    controller = build()
    up(controller, centre(controller, (1, 1)), LEFT)
    assert not controller.game.board.is_open((1, 1))


def test_smiley_restarts_only_after_game_over():
    controller = build()
    x, y, width, height = controller.layout.smiley_rect
    smiley = (x + width // 2, y + height // 2)
    click(controller, (1, 1))
    down(controller, smiley, LEFT)
    up(controller, smiley, LEFT)
    assert controller.game.state == GameState.PLAYING
    click(controller, (0, 0))
    down(controller, smiley, LEFT)
    up(controller, smiley, LEFT)
    assert controller.game.state == GameState.READY


def prepare_chord(chord):
    controller = build(chord)
    click(controller, (1, 1))
    click(controller, (0, 0), RIGHT)
    click(controller, (2, 0), RIGHT)
    return controller


def test_chord_by_left_click():
    controller = prepare_chord("left")
    click(controller, (1, 1))
    assert controller.game.board.is_open((2, 2))


@pytest.mark.parametrize("first, second", [(LEFT, RIGHT), (RIGHT, LEFT)])
def test_chord_by_both_buttons(first, second):
    controller = prepare_chord("both")
    click(controller, (1, 1))
    assert not controller.game.board.is_open((2, 2))
    position = centre(controller, (1, 1))
    down(controller, position, first)
    down(controller, position, second)
    up(controller, position, first)
    assert controller.game.board.is_open((2, 2))
    up(controller, position, second)


def test_chord_by_enter_in_both_mode():
    controller = prepare_chord("both")
    controller.cursor = (1, 1)
    key(controller, pygame.K_RETURN)
    assert controller.game.board.is_open((2, 2))


def test_both_buttons_on_closed_cell_do_not_open():
    controller = build("both")
    position = centre(controller, (5, 5))
    down(controller, position, LEFT)
    down(controller, position, RIGHT)
    up(controller, position, LEFT)
    up(controller, position, RIGHT)
    assert not controller.game.board.is_open((5, 5))
    assert not controller.game.board.is_flagged((5, 5))


def test_drag_from_smiley_does_not_open():
    controller = build()
    x, y, width, height = controller.layout.smiley_rect
    down(controller, (x + width // 2, y + height // 2), LEFT)
    up(controller, centre(controller, (4, 4)), LEFT)
    assert not controller.game.board.is_open((4, 4))
