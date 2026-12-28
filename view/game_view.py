"""Заглушка игрового экрана: панель и закрытые клетки."""
import pygame


class GameView:
    MIN_WIDTH = 240
    BACKGROUND = (192, 192, 192)
    LIGHT = (255, 255, 255)
    DARK = (128, 128, 128)
    TEXT = (0, 0, 0)

    def __init__(self, translator, panel_height: int):
        self.translator = translator
        self.panel_height = panel_height
        self.font = pygame.font.SysFont("arial", 20)

    def window_size(self, settings, size: int) -> tuple:
        width = max(settings.width * size, self.MIN_WIDTH)
        return width, settings.height * size + self.panel_height

    def draw(self, surface, settings, size: int) -> None:
        surface.fill(self.BACKGROUND)
        label = self.font.render(self.translator.tr("game_stub"), True, self.TEXT)
        surface.blit(label, label.get_rect(
            center=(surface.get_width() // 2, self.panel_height // 2)))
        left = (surface.get_width() - settings.width * size) // 2
        for row in range(settings.height):
            for column in range(settings.width):
                self._draw_cell(surface, pygame.Rect(
                    left + column * size, self.panel_height + row * size, size, size))

    def _draw_cell(self, surface, cell) -> None:
        """Ненажатая кнопка: светлые верх и лево, тёмные низ и право."""
        edge = max(2, cell.width // 10)
        pygame.draw.rect(surface, self.DARK, cell)
        pygame.draw.polygon(surface, self.LIGHT,
                            (cell.topleft, cell.topright, cell.bottomleft))
        pygame.draw.rect(surface, self.BACKGROUND, cell.inflate(-2 * edge, -2 * edge))
