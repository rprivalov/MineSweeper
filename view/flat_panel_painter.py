"""Плоская панель (тёмная тема и карта): цифры шрифтом и смайлик."""
import pygame

from view.panel_painter import PanelPainter


class FlatPanelPainter(PanelPainter):
    FONT_SIZE = 30

    def __init__(self, theme):
        super().__init__(theme)
        self.font = pygame.font.SysFont("arial", self.FONT_SIZE, bold=True)

    def draw_counter(self, surface, value: int, left: int, top: int) -> None:
        image = self.font.render(self.text(value), True, self.theme.PANEL_TEXT)
        box = pygame.Rect(left, top, self.counter_width(), self.DIGIT_HEIGHT + 4)
        surface.blit(image, image.get_rect(center=box.center))

    def _draw_button(self, surface, area) -> None:
        """Смайлик без кнопки под ним."""
