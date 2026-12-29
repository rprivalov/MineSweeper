"""Итоги партии."""
from dataclasses import dataclass


@dataclass(frozen=True)
class GameResult:
    MIN_TIME = 0.01  # защита от деления на ноль

    time: float
    bbbv: int
    clicks: int
    won: bool

    @classmethod
    def from_game(cls, game) -> "GameResult":
        return cls(time=round(game.duration, 2), bbbv=game.board.bbbv,
                   clicks=game.clicks, won=game.won)

    @property
    def bbbv_per_sec(self):
        """3BV в секунду; None при проигрыше."""
        if not self.won:
            return None
        return self.bbbv / max(self.time, self.MIN_TIME)

    @property
    def efficiency(self):
        """3BV к числу кликов в процентах; None при проигрыше."""
        if not self.won or not self.clicks:
            return None
        return self.bbbv / self.clicks * 100
