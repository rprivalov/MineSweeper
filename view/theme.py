"""Темы: цвета и художники поля. Карта пока рисует поле классикой (#7)."""
from dataclasses import dataclass

from view.cell_painter import CellPainter
from view.dark_cell_painter import DarkCellPainter
from view.dark_panel_painter import DarkPanelPainter
from view.panel_painter import PanelPainter


@dataclass(frozen=True)
class MenuColors:
    """Цвета экрана настроек."""

    background: tuple
    text: tuple
    value: tuple
    locked: tuple
    hint: tuple
    selected: tuple


class Theme:
    """Классика Windows; от неё наследуются остальные темы."""

    MENU = {
        "classic": MenuColors(
            background=(192, 192, 192), text=(0, 0, 0), value=(0, 0, 128),
            locked=(110, 110, 110), hint=(50, 50, 50), selected=(0, 110, 0)),
        "dark": MenuColors(
            background=(26, 27, 32), text=(232, 234, 240), value=(255, 209, 102),
            locked=(105, 110, 125), hint=(150, 155, 170), selected=(100, 181, 246)),
        "map": MenuColors(
            background=(232, 220, 192), text=(61, 51, 36), value=(31, 78, 140),
            locked=(140, 126, 98), hint=(100, 88, 65), selected=(170, 40, 30)),
    }
    FACE = (192, 192, 192)
    LIGHT = (255, 255, 255)
    DARK = (128, 128, 128)
    BLACK = (0, 0, 0)
    FLAG = (255, 0, 0)
    EXPLODED = (255, 0, 0)
    DIGIT_ON = (255, 30, 30)
    DIGIT_OFF = (70, 0, 0)
    SMILEY = (255, 255, 0)
    NUMBERS = {
        1: (0, 0, 255), 2: (0, 128, 0), 3: (255, 0, 0), 4: (0, 0, 128),
        5: (128, 0, 0), 6: (0, 128, 128), 7: (0, 0, 0), 8: (128, 128, 128),
    }
    BACKGROUND = FACE
    INK = BLACK  # древко флажка и мина
    GLINT = LIGHT  # блик на мине
    CROSS = BLACK
    CURSOR = BLACK
    RESULT_BOX, RESULT_BORDER, RESULT_TEXT = LIGHT, DARK, BLACK
    CELL_PAINTER, PANEL_PAINTER = CellPainter, PanelPainter

    @staticmethod
    def for_name(name: str) -> "Theme":
        return DarkTheme() if name == "dark" else Theme()

    def corner(self, size: int) -> int:
        """Радиус скругления клетки."""
        return 0

    def cell_painter(self, size: int) -> CellPainter:
        return self.CELL_PAINTER(self, size)

    def panel_painter(self) -> PanelPainter:
        return self.PANEL_PAINTER(self)


class DarkTheme(Theme):
    """Тёмная плоская (эскиз themes/minesweeper_dark.png)."""

    BACKGROUND = (26, 27, 32)
    CLOSED = (65, 72, 88)
    FACE = (35, 37, 46)  # открытая клетка
    INK = (232, 234, 240)
    GLINT = BACKGROUND
    FLAG = (255, 107, 107)
    EXPLODED = (201, 48, 62)
    CROSS = CURSOR = SMILEY = (255, 209, 62)
    BLACK = (26, 27, 32)  # черты смайлика
    PANEL_TEXT = INK
    RESULT_BOX, RESULT_BORDER, RESULT_TEXT = (35, 37, 46), (100, 181, 246), INK
    NUMBERS = {
        1: (100, 181, 246), 2: (98, 214, 140), 3: (255, 107, 107),
        4: (186, 150, 255), 5: (255, 167, 88), 6: (77, 208, 225),
        7: (232, 234, 240), 8: (150, 155, 170),
    }
    CELL_PAINTER, PANEL_PAINTER = DarkCellPainter, DarkPanelPainter

    def corner(self, size: int) -> int:
        return size // 6
