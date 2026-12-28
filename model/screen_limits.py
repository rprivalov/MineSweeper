"""Пределы размеров поля для экрана."""


class ScreenLimits:
    MIN_CELL, MAX_CELL = 15, 90
    MIN_SIDE, MAX_SIDE = 1, 100
    MARGIN_WIDTH = 20
    MARGIN_HEIGHT = 100  # заголовок окна и панель задач
    PANEL_HEIGHT = 60

    def __init__(self, screen_width: int, screen_height: int):
        self.field_width = screen_width - self.MARGIN_WIDTH
        self.field_height = screen_height - self.MARGIN_HEIGHT - self.PANEL_HEIGHT

    def max_width(self, cell_size: int) -> int:
        return self._clamp(self.field_width // cell_size, self.MIN_SIDE, self.MAX_SIDE)

    def max_height(self, cell_size: int) -> int:
        return self._clamp(self.field_height // cell_size, self.MIN_SIDE, self.MAX_SIDE)

    @staticmethod
    def _clamp(value: int, low: int, high: int) -> int:
        return max(low, min(value, high))
