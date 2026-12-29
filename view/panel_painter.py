"""Панель: счётчик мин, смайлик и таймер."""
import pygame


class PanelPainter:
    DIGIT_WIDTH, DIGIT_HEIGHT, THICKNESS = 18, 34, 4
    MARGIN = 6
    # сегменты: верх, правые, низ, левые, середина
    SEGMENTS = {
        "0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc",
        "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abfgcd",
        "-": "g",
    }

    def __init__(self, theme):
        self.theme = theme

    def draw_counter(self, surface, value: int, left: int, top: int) -> None:
        text = self.text(value)
        step = self.DIGIT_WIDTH + 2
        pygame.draw.rect(surface, self.theme.BLACK, (
            left, top, len(text) * step + 2, self.DIGIT_HEIGHT + 4))
        for index, sign in enumerate(text):
            self._digit(surface, sign, left + 2 + index * step, top + 2)

    @staticmethod
    def text(value: int) -> str:
        """Три знака с ведущими нулями."""
        return f"{max(-99, min(value, 999)):03d}"

    def counter_width(self) -> int:
        return 3 * (self.DIGIT_WIDTH + 2) + 2

    def draw_smiley(self, surface, rect: tuple, won: bool, lost: bool) -> None:
        area = pygame.Rect(rect)
        self._draw_button(surface, area)
        black = self.theme.SMILEY_INK
        cx, cy = area.center
        radius = area.width // 2 - self.MARGIN
        pygame.draw.circle(surface, self.theme.SMILEY, area.center, radius)
        pygame.draw.circle(surface, black, area.center, radius, 1)
        for x in (cx - radius // 3, cx + radius // 3):
            y = cy - radius // 4
            if lost:
                pygame.draw.line(surface, black, (x - 3, y - 3), (x + 3, y + 3), 2)
                pygame.draw.line(surface, black, (x - 3, y + 3), (x + 3, y - 3), 2)
            elif won:
                pygame.draw.circle(surface, black, (x, y), 4)
            else:
                pygame.draw.circle(surface, black, (x, y), 2)
        if won:  # очки
            y = cy - radius // 4
            pygame.draw.line(surface, black, (cx - radius + 2, y),
                             (cx + radius - 2, y), 2)
        mouth_y = cy + radius // 3
        half = radius // 2
        middle = mouth_y - 4 if lost else mouth_y + 4
        pygame.draw.lines(surface, black, False, (
            (cx - half, mouth_y), (cx, middle), (cx + half, mouth_y)), 2)

    def _draw_button(self, surface, area) -> None:
        pygame.draw.rect(surface, self.theme.FACE, area)
        pygame.draw.lines(surface, self.theme.LIGHT, False,
                          (area.bottomleft, area.topleft, area.topright), 3)
        pygame.draw.lines(surface, self.theme.DARK, False,
                          (area.bottomleft, area.bottomright, area.topright), 3)

    def _digit(self, surface, sign: str, x: int, y: int) -> None:
        w, h, t = self.DIGIT_WIDTH, self.DIGIT_HEIGHT, self.THICKNESS
        half = h // 2
        bars = {
            "a": (x + t, y, w - 2 * t, t), "d": (x + t, y + h - t, w - 2 * t, t),
            "g": (x + t, y + half - t // 2, w - 2 * t, t),
            "f": (x, y + t // 2, t, half - t), "b": (x + w - t, y + t // 2, t, half - t),
            "e": (x, y + half + t // 2, t, half - t),
            "c": (x + w - t, y + half + t // 2, t, half - t),
        }
        for name, bar in bars.items():
            lit = name in self.SEGMENTS[sign]
            color = self.theme.DIGIT_ON if lit else self.theme.DIGIT_OFF
            pygame.draw.rect(surface, color, bar)
