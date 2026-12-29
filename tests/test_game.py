"""Тесты состояний игры (кейсы 10-15)."""
import random

import pytest

from model.board import Board
from model.game import Game, GameState
from model.settings import Settings


class FakeClock:
    def __init__(self):
        self.now = 100.0

    def __call__(self):
        return self.now


@pytest.fixture
def clock():
    return FakeClock()


@pytest.fixture
def game(clock):
    board = Board.from_mines(5, 5, [(0, 0), (2, 0)])
    return Game(Settings(), random.Random(1), clock, board=board)


def test_mine_on_first_move_loses(game):
    assert game.state == GameState.READY
    game.open((0, 0))
    assert game.state == GameState.LOST


def test_win_without_flags(game):
    game.open((4, 4))
    assert game.state == GameState.PLAYING
    game.open((1, 0))
    assert game.state == GameState.WON
    assert game.board.is_flagged((0, 0)) and game.board.is_flagged((2, 0))
    assert game.mines_left == 0


def test_moves_after_end_are_ignored(game):
    game.open((0, 0))
    game.open((1, 1))
    game.toggle_flag((3, 3))
    assert not game.board.is_open((1, 1))
    assert not game.board.is_flagged((3, 3))


def test_timer(game, clock):
    game.toggle_flag((3, 3))
    clock.now += 50
    assert game.elapsed() == 0
    game.open((1, 1))
    clock.now += 7.9
    assert game.elapsed() == 7
    game.open((0, 0))
    clock.now += 100
    assert game.elapsed() == 7


def test_timer_limit(game, clock):
    game.open((1, 1))
    clock.now += 5000
    assert game.elapsed() == 999


def test_mines_left_can_be_negative(game):
    for column in range(3):
        game.toggle_flag((column, 4))
    assert game.mines_left == -1


def test_new_game_resets(game, clock):
    game.open((0, 0))
    game.new_game()
    assert game.state == GameState.READY
    assert game.elapsed() == 0
    assert (game.board.width, game.board.height) == (9, 9)
    assert len(game.board.mine_cells) == 10
    assert game.board.exploded is None
    old = game.board.mine_cells
    game.new_game()
    assert game.board.mine_cells != old
