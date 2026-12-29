"""Тесты 3BV, кликов и длительности (кейсы 1-6, 10)."""
import random

import pytest

from model.board import Board
from model.game import Game
from model.settings import Settings


class FakeClock:
    def __init__(self):
        self.now = 100.0

    def __call__(self):
        return self.now


@pytest.mark.parametrize("width, height, mines, expected", [
    (5, 5, [(0, 0)], 1),                    # одна пустая область
    (9, 1, [(3, 0), (5, 0)], 3),            # две области и отдельное число
    (3, 3, [(1, 1)], 8),                    # пустых клеток нет
    (100, 61, [(0, 0)], 1),
])
def test_bbbv(width, height, mines, expected):
    assert Board.from_mines(width, height, mines).bbbv == expected


def test_bbbv_does_not_depend_on_state():
    board = Board.from_mines(9, 1, [(3, 0), (5, 0)])
    board.toggle_flag((0, 0))
    board.open((4, 0))
    assert board.bbbv == 3


@pytest.fixture
def clock():
    return FakeClock()


@pytest.fixture
def game(clock):
    board = Board.from_mines(5, 5, [(0, 0), (2, 0)])
    return Game(Settings(), random.Random(1), clock, board=board)


def test_every_action_is_a_click(game):
    game.toggle_flag((0, 0))    # флажок
    game.open((0, 0))           # по флажку, без результата
    game.chord((3, 3))          # аккорд до начала, без результата
    game.open((1, 1))           # открытие
    game.open((1, 1))           # повторное открытие
    game.chord((1, 1))          # аккорд с одним флажком
    game.toggle_flag((1, 1))    # флажок на открытой клетке
    game.miss()                 # пустой клик
    assert game.clicks == 8


def test_clicks_stop_after_end_and_reset(game):
    game.open((0, 0))
    game.open((1, 1))
    game.toggle_flag((3, 3))
    game.chord((1, 1))
    game.miss()
    assert game.clicks == 1
    game.new_game()
    assert game.clicks == 0


def test_duration(game, clock):
    clock.now += 5
    assert game.duration == 0
    game.open((1, 1))
    clock.now += 7.25
    assert game.duration == pytest.approx(7.25)
    game.open((0, 0))
    clock.now += 100
    assert game.duration == pytest.approx(7.25)
