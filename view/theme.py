"""Темы: цвета и художники поля: классика, тёмная и штабная карта."""
from dataclasses import dataclass

from view.cell_painter import CellPainter
from view.dark_cell_painter import DarkCellPainter
from view.flat_panel_painter import FlatPanelPainter
from view.map_cell_painter import MapCellPainter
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
    SMILEY_INK = BLACK  # глаза и рот
    RESULT_BOX, RESULT_BORDER, RESULT_TEXT = LIGHT, DARK, BLACK
    CELL_PAINTER, PANEL_PAINTER = CellPainter, PanelPainter

    @staticmethod
    def for_name(name: str) -> "Theme":
        themes = {"dark": DarkTheme, "map": MapTheme}
        return themes.get(name, Theme)()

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
    SMILEY_INK = BACKGROUND
    PANEL_TEXT = INK
    RESULT_BOX, RESULT_BORDER, RESULT_TEXT = (35, 37, 46), (100, 181, 246), INK
    NUMBERS = {
        1: (100, 181, 246), 2: (98, 214, 140), 3: (255, 107, 107),
        4: (186, 150, 255), 5: (255, 167, 88), 6: (77, 208, 225),
        7: (232, 234, 240), 8: (150, 155, 170),
    }
    CELL_PAINTER, PANEL_PAINTER = DarkCellPainter, FlatPanelPainter

    def corner(self, size: int) -> int:
        return size // 6


class MapTheme(Theme):
    """Штабная карта (эскиз themes/minesweeper_map.png)."""

    BACKGROUND = (232, 220, 192)
    CLOSED = (201, 185, 141)
    FACE = (242, 234, 208)  # открытая клетка
    GRID = (138, 122, 82)
    HATCH = (170, 153, 110)
    INK = SMILEY_INK = (61, 51, 36)
    GLINT = FACE
    FLAG = CURSOR = (176, 38, 30)
    EXPLODED = (224, 138, 110)
    CROSS = (31, 78, 140)
    SMILEY = (255, 209, 62)
    PANEL_TEXT = INK
    RESULT_BOX, RESULT_BORDER, RESULT_TEXT = FACE, GRID, INK
    NUMBERS = {
        1: (31, 78, 140), 2: (58, 107, 46), 3: (164, 48, 32),
        4: (92, 45, 120), 5: (140, 80, 20), 6: (20, 110, 110),
        7: (40, 35, 25), 8: (110, 100, 80),
    }
    CELL_PAINTER, PANEL_PAINTER = MapCellPainter, FlatPanelPainter
