"""Масштаб поля: размер клетки на экране."""
from model.screen_limits import ScreenLimits


class DisplayScale:
    """Считается при старте игры, настройки игрока не меняет."""

    def __init__(self, limits: ScreenLimits, settings_window: tuple):
        self.limits = limits
        self.window_width, self.window_height = settings_window

    def cell_size(self, settings) -> int:
        cell = settings.cell_size
        width, height = settings.width, settings.height
        panel = self.limits.PANEL_HEIGHT
        if (width * cell <= self.window_width
                and height * cell + panel <= self.window_height):
            grown = min(self.window_width // width,
                        (self.window_height - panel) // height,
                        self.limits.MAX_CELL)
            cell = max(cell, grown)
        return max(1, min(cell, self.limits.field_width // width,
                          self.limits.field_height // height))
