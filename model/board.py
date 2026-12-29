"""Игровое поле: мины, числа, открытие, флажки и аккорд.

Клетка задаётся парой (столбец, строка).
"""


class Board:
    def __init__(self, width: int, height: int, mines: int, rng):
        self.width, self.height = width, height
        cells = [(column, row) for row in range(height) for column in range(width)]
        self.mine_cells = frozenset(rng.sample(cells, mines))
        self.exploded = None
        self._opened = set()
        self._flagged = set()
        self._numbers = {}  # уже посчитанные числа клеток
        self._bbbv = None

    @classmethod
    def from_mines(cls, width: int, height: int, mine_cells) -> "Board":
        """Поле с заданными минами."""
        board = cls(width, height, 0, _NoMines())
        board.mine_cells = frozenset(mine_cells)
        return board

    @property
    def flags(self) -> int:
        return len(self._flagged)

    @property
    def cleared(self) -> bool:
        """Открыты все клетки без мин."""
        safe = self.width * self.height - len(self.mine_cells)
        return len(self._opened - self.mine_cells) == safe

    def is_mine(self, cell) -> bool:
        return cell in self.mine_cells

    def is_open(self, cell) -> bool:
        return cell in self._opened

    def is_flagged(self, cell) -> bool:
        return cell in self._flagged

    def neighbours(self, cell) -> list:
        column, row = cell
        return [(c, r)
                for r in range(max(0, row - 1), min(self.height, row + 2))
                for c in range(max(0, column - 1), min(self.width, column + 2))
                if (c, r) != cell]

    def number(self, cell) -> int:
        if cell not in self._numbers:
            self._numbers[cell] = sum(
                near in self.mine_cells for near in self.neighbours(cell))
        return self._numbers[cell]

    @property
    def bbbv(self) -> int:
        """Минимум левых кликов без флажков: пустые области и отдельные числа."""
        if self._bbbv is None:
            self._bbbv = self._count_bbbv()
        return self._bbbv

    def _count_bbbv(self) -> int:
        safe = [(column, row)
                for row in range(self.height) for column in range(self.width)
                if (column, row) not in self.mine_cells]
        covered, clicks = set(), 0
        for cell in safe:  # сначала пустые области вместе с краями
            if cell in covered or self.number(cell):
                continue
            clicks += 1
            covered.add(cell)
            stack = [cell]
            while stack:
                for near in self.neighbours(stack.pop()):
                    if near not in covered:
                        covered.add(near)
                        if not self.number(near):
                            stack.append(near)
        return clicks + sum(cell not in covered for cell in safe)

    def open(self, cell) -> None:
        """Открывает клетку; пустая область раскрывается без рекурсии."""
        if cell in self._opened or cell in self._flagged:
            return
        self._opened.add(cell)
        if cell in self.mine_cells:
            self.exploded = self.exploded or cell
            return
        stack = [cell]
        while stack:
            current = stack.pop()
            if self.number(current):
                continue
            for near in self.neighbours(current):
                if near not in self._opened and near not in self._flagged:
                    self._opened.add(near)
                    stack.append(near)

    def toggle_flag(self, cell) -> None:
        if cell not in self._opened:
            self._flagged ^= {cell}

    def chord(self, cell) -> None:
        """Открывает соседей числа, если флажков вокруг ровно столько же."""
        if cell not in self._opened or not self.number(cell):
            return
        near = self.neighbours(cell)
        if sum(item in self._flagged for item in near) == self.number(cell):
            for item in near:
                self.open(item)

    def flag_all_mines(self) -> None:
        self._flagged = set(self.mine_cells)


class _NoMines:
    """Замена генератора для поля с заданными минами."""

    @staticmethod
    def sample(cells, count) -> list:
        return []
