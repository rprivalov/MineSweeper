"""Экран настроек."""
import pygame

from view.theme import Theme


class SettingsView:
    SIZE = (640, 564)
    ROW_TOP, ROW_STEP = 90, 44
    NAME_X, LEFT_X, VALUE_X, RIGHT_X = 50, 340, 450, 560
    LANGUAGE_NAMES = {
        "en": "English", "ru": "Русский", "fr": "Français",
        "de": "Deutsch", "es": "Español", "it": "Italiano",
    }

    def __init__(self, translator):
        self.translator = translator
        self.title_font = pygame.font.SysFont("arial", 40, bold=True)
        self.font = pygame.font.SysFont("arial", 24)
        self.hint_font = pygame.font.SysFont("arial", 16)
        self.hitboxes = []  # (прямоугольник, строка, направление)

    def draw(self, surface, settings, rows: tuple, selected: int) -> None:
        tr = self.translator.tr
        self.colors = Theme.MENU[settings.theme]
        surface.fill(self.colors.background)
        self.hitboxes = []
        self._text(surface, tr("title"), self.title_font, self.colors.text,
                   (self.SIZE[0] // 2, 45), 600)
        for index, row in enumerate(rows):
            y = self.ROW_TOP + index * self.ROW_STEP + 20
            if row == "start":
                area = pygame.Rect(170, y - 4, 300, 56)
                self._text(surface, tr("start"), self.title_font, self.colors.text,
                           area.center, 280)
                self.hitboxes.append((area, index, 0))
            else:
                area = pygame.Rect(30, y - 19, 580, 38)
                self._draw_row(surface, settings, row, index, y)
            if index == selected:
                pygame.draw.rect(surface, self.colors.selected, area, 2)
        self._text(surface, tr("hint"), self.hint_font, self.colors.hint,
                   (self.SIZE[0] // 2, self.SIZE[1] - 18), 620)

    def hit(self, position):
        """Строка и направление под указателем мыши или None."""
        for area, row, direction in self.hitboxes:
            if area.collidepoint(position):
                return row, direction
        return None

    def _draw_row(self, surface, settings, row: str, index: int, y: int) -> None:
        locked = settings.locked and row in ("width", "height", "mines")
        color = self.colors.locked if locked else self.colors.value
        name = self.translator.tr(row)
        image = self._fit(self.font.render(name, True, self.colors.text), 250)
        surface.blit(image, image.get_rect(midleft=(self.NAME_X, y)))
        self._text(surface, self._value(settings, row), self.font, color,
                   (self.VALUE_X, y), 180)
        for x, sign, direction in ((self.LEFT_X, "<", -1), (self.RIGHT_X, ">", 1)):
            self._text(surface, sign, self.font, color, (x, y), 30)
            self.hitboxes.append(
                (pygame.Rect(x - 18, y - 18, 36, 36), index, direction))

    def _value(self, settings, row: str) -> str:
        if row == "level":
            return self.translator.tr(settings.level.value)
        if row == "chord":
            return self.translator.tr(f"chord_{settings.chord}")
        if row == "theme":
            return self.translator.tr(f"theme_{settings.theme}")
        if row == "language":
            return self.LANGUAGE_NAMES[settings.language]
        return str(getattr(settings, row))

    def _text(self, surface, text, font, color, center, max_width) -> None:
        image = self._fit(font.render(text, True, color), max_width)
        surface.blit(image, image.get_rect(center=center))

    @staticmethod
    def _fit(image, max_width: int):
        """Сжимает надпись, не помещающуюся в своё место."""
        if image.get_width() <= max_width:
            return image
        height = image.get_height() * max_width // image.get_width()
        return pygame.transform.smoothscale(image, (max_width, height))
