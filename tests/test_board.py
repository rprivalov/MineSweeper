"""Тесты поля (кейсы 1-9). Клетка задаётся парой (столбец, строка)."""
import random

import pytest

from model.board import Board


def cells(board):
    return [(c, r) for r in range(board.height) for c in range(board.width)]


def opened(board):
    return {cell for cell in cells(board) if board.is_open(cell)}


@pytest.fixture
def board():
    """5x5: мины в (0,0) и (2,0)."""
    return Board.from_mines(5, 5, [(0, 0), (2, 0)])


def test_random_mines_count_and_seed():
    first = Board(30, 16, 99, random.Random(1))
    second = Board(30, 16, 99, random.Random(1))
    other = Board(30, 16, 99, random.Random(2))
    assert len(first.mine_cells) == 99
    assert first.mine_cells == second.mine_cells
    assert first.mine_cells != other.mine_cells


@pytest.mark.parametrize("cell, number", [
    ((1, 0), 2), ((0, 1), 1), ((1, 1), 2), ((3, 0), 1), ((4, 4), 0),
])
def test_numbers(board, cell, number):
    assert board.number(cell) == number


def test_open_number_opens_one_cell(board):
    board.open((1, 1))
    assert opened(board) == {(1, 1)}
    assert board.exploded is None


def test_open_empty_area_with_border(board):
    board.open((4, 4))
    closed = set(cells(board)) - opened(board)
    assert closed == {(0, 0), (1, 0), (2, 0)}
    assert board.cleared is False


def test_flood_skips_flags(board):
    board.toggle_flag((4, 2))
    board.open((4, 4))
    assert not board.is_open((4, 2))


def test_big_field_has_no_recursion_limit():
    big = Board.from_mines(100, 61, [(0, 0)])
    big.open((99, 60))
    assert len(opened(big)) == 100 * 61 - 1
    assert big.cleared


def test_flags(board):
    board.toggle_flag((0, 0))
    assert board.is_flagged((0, 0)) and board.flags == 1
    board.open((0, 0))
    assert not board.is_open((0, 0)) and board.exploded is None
    board.toggle_flag((0, 0))
    assert board.flags == 0
    board.open((1, 1))
    board.toggle_flag((1, 1))
    assert not board.is_flagged((1, 1))


def test_chord_opens_neighbours(board):
    board.open((1, 1))
    board.toggle_flag((0, 0))
    board.toggle_flag((2, 0))
    board.chord((1, 1))
    assert {(1, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2)} <= opened(board)
    assert board.exploded is None


def test_chord_with_wrong_flag_count_does_nothing(board):
    board.open((1, 1))
    board.toggle_flag((0, 0))
    board.chord((1, 1))
    assert opened(board) == {(1, 1)}


def test_chord_with_wrong_flag_explodes(board):
    board.open((1, 1))
    board.toggle_flag((0, 0))
    board.toggle_flag((1, 0))
    board.chord((1, 1))
    assert board.exploded == (2, 0)


def test_number_is_cached():
    board = Board.from_mines(3, 3, [(0, 0)])
    assert board.number((1, 1)) == 1
    assert board.number((1, 1)) == 1
    assert board._numbers == {(1, 1): 1}
