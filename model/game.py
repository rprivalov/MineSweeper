"""Партия: состояние, таймер и счётчик мин."""
from enum import Enum

from model.board import Board


class GameState(Enum):
    READY = "ready"
    PLAYING = "playing"
    WON = "won"
    LOST = "lost"


class Game:
    MAX_TIME = 999

    def __init__(self, settings, rng, clock, board: Board = None):
        self.settings = settings
        self.rng = rng
        self.clock = clock  # функция, возвращающая секунды
        self.new_game()
        if board is not None:
            self.board = board

    @property
    def over(self) -> bool:
        return self.state in (GameState.WON, GameState.LOST)

    @property
    def mines_left(self) -> int:
        return len(self.board.mine_cells) - self.board.flags

    def new_game(self) -> None:
        s = self.settings
        self.board = Board(s.width, s.height, s.mines, self.rng)
        self.state = GameState.READY
        self._started = self._finished = None

    def elapsed(self) -> int:
        if self._started is None:
            return 0
        end = self.clock() if self._finished is None else self._finished
        return min(int(end - self._started), self.MAX_TIME)

    def open(self, cell) -> None:
        if self.over or self.board.is_flagged(cell):
            return
        if self.state == GameState.READY:
            self.state = GameState.PLAYING
            self._started = self.clock()
        self.board.open(cell)
        self._check_end()

    def toggle_flag(self, cell) -> None:
        if not self.over:
            self.board.toggle_flag(cell)

    def chord(self, cell) -> None:
        if self.state == GameState.PLAYING:
            self.board.chord(cell)
            self._check_end()

    def _check_end(self) -> None:
        if self.board.exploded is not None:
            self.state = GameState.LOST
        elif self.board.cleared:
            self.state = GameState.WON
            self.board.flag_all_mines()
        else:
            return
        self._finished = self.clock()
