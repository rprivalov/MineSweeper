"""Геометрия игрового окна в пикселях."""


class BoardLayout:
    SMILEY_MARGIN = 8

    def __init__(self, width: int, height: int, cell_size: int,
                 panel_height: int, min_width: int):
        self.columns, self.rows = width, height
        self.cell_size = cell_size
        self.panel_height = panel_height
        field_width = width * cell_size
        self.window_size = (max(field_width, min_width),
                            height * cell_size + panel_height)
        self.left = (self.window_size[0] - field_width) // 2

    @property
    def smiley_rect(self) -> tuple:
        side = self.panel_height - 2 * self.SMILEY_MARGIN
        return ((self.window_size[0] - side) // 2, self.SMILEY_MARGIN, side, side)

    def cell_rect(self, cell) -> tuple:
        column, row = cell
        size = self.cell_size
        return (self.left + column * size, self.panel_height + row * size,
                size, size)

    def cell_at(self, point):
        """Клетка под точкой или None."""
        column = (point[0] - self.left) // self.cell_size
        row = (point[1] - self.panel_height) // self.cell_size
        if 0 <= column < self.columns and 0 <= row < self.rows:
            return column, row
        return None
