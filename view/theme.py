"""Палитры тем. Игровое поле пока всегда классическое (#7)."""
from dataclasses import dataclass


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
