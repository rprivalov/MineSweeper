"""Настройки игры и правила их изменения."""
from model.levels import Level
from model.screen_limits import ScreenLimits


class Settings:
    CHORDS = ("left", "both")
    THEMES = ("classic", "dark", "map")
    LANGUAGES = ("en", "ru", "fr", "de", "es", "it")
    CELL_STEP = 5
    FAST_FACTOR = 10

    def __init__(self, level=Level.BEGINNER, cell_size=30, width=9, height=9,
                 mines=10, chord="left", language="en", theme="classic"):
        self.level = level
        self.cell_size = cell_size
        self.width, self.height, self.mines = width, height, mines
        self.chord = chord
        self.language = language
        self.theme = theme
        if self.locked:
            self.set_level(level)

    @property
    def locked(self) -> bool:
        """На стандартных уровнях поле и мины не меняются."""
        return self.level != Level.CUSTOM

    def set_level(self, level: Level) -> None:
        self.level = level
        self.width, self.height, self.mines = level.preset

    def change(self, name: str, direction: int, limits: ScreenLimits,
               fast: bool = False) -> None:
        """Меняет параметр на один шаг (direction: -1 или 1)."""
        step = direction * (self.FAST_FACTOR if fast else 1)
        if name == "level":
            self.set_level(self._cycle(tuple(Level), self.level, direction))
            self.fit_to(limits)
        elif name == "chord":
            self.chord = self._cycle(self.CHORDS, self.chord, direction)
        elif name == "theme":
            self.theme = self._cycle(self.THEMES, self.theme, direction)
        elif name == "language":
            self.language = self._cycle(self.LANGUAGES, self.language, direction)
        elif name == "cell_size":
            self.cell_size = self._clamp(
                self.cell_size + step * self.CELL_STEP,
                limits.MIN_CELL, limits.MAX_CELL)
        elif not self.locked:
            self._change_field(name, step, limits)

    def fit_to(self, limits: ScreenLimits) -> None:
        """Урезает поле Custom, не помещающееся даже при минимальной клетке."""
        if not self.locked:
            self.width = min(self.width, limits.max_width(limits.MIN_CELL))
            self.height = min(self.height, limits.max_height(limits.MIN_CELL))
            self._fit_mines()

    def to_dict(self) -> dict:
        return {
            "level": self.level.value, "cell_size": self.cell_size,
            "width": self.width, "height": self.height, "mines": self.mines,
            "chord": self.chord, "language": self.language, "theme": self.theme,
        }

    @classmethod
    def from_dict(cls, data) -> "Settings":
        """Неверное значение заменяется значением по умолчанию."""
        settings = cls()
        if not isinstance(data, dict):
            return settings
        level = data.get("level")
        if level in [item.value for item in Level]:
            settings.set_level(Level(level))
        ranges = {"cell_size": (ScreenLimits.MIN_CELL, ScreenLimits.MAX_CELL)}
        if not settings.locked:
            side = (ScreenLimits.MIN_SIDE, ScreenLimits.MAX_SIDE)
            ranges.update(width=side, height=side,
                          mines=(1, ScreenLimits.MAX_SIDE ** 2 - 1))
        for name, (low, high) in ranges.items():
            value = data.get(name)
            if type(value) is int and low <= value <= high:
                setattr(settings, name, value)
        if settings.width * settings.height < 2:
            settings.width, settings.height = Level.CUSTOM.preset[:2]
        settings._fit_mines()
        for name, allowed in (("chord", cls.CHORDS), ("language", cls.LANGUAGES),
                              ("theme", cls.THEMES)):
            if data.get(name) in allowed:
                setattr(settings, name, data[name])
        return settings

    def _change_field(self, name: str, step: int, limits: ScreenLimits) -> None:
        if name == "mines":
            self.mines += step
        else:
            other = self.height if name == "width" else self.width
            low = 2 if other == 1 else limits.MIN_SIDE  # не меньше двух клеток
            high = (limits.max_width(limits.MIN_CELL) if name == "width"
                    else limits.max_height(limits.MIN_CELL))
            setattr(self, name,
                    self._clamp(getattr(self, name) + step, low, max(low, high)))
        self._fit_mines()

    def _fit_mines(self) -> None:
        self.mines = self._clamp(self.mines, 1, self.width * self.height - 1)

    @staticmethod
    def _clamp(value: int, low: int, high: int) -> int:
        return max(low, min(value, high))

    @staticmethod
    def _cycle(values: tuple, current, direction: int):
        return values[(values.index(current) + direction) % len(values)]
