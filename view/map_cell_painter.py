"""Клетки штабной карты: сетка и штриховка закрытых клеток."""
import pygame

from view.cell_painter import CellPainter


class MapCellPainter(CellPainter):
    MIN_HATCH_SIZE = 20  # мельче штриховка мешает читать поле
    HATCH_LINES = (((0.22, 0.82), (0.42, 0.18)), ((0.58, 0.82), (0.78, 0.18)))

    def _raised(self):
        image = self._flat(self.theme.CLOSED)
        if self.size >= self.MIN_HATCH_SIZE:
            width = max(1, self.size // 40)
            for start, end in self.HATCH_LINES:
                pygame.draw.line(image, self.theme.HATCH,
                                 *self._points(start, end), width)
        return image

    def _flat(self, color):
        image = pygame.Surface((self.size, self.size))
        image.fill(color)
        pygame.draw.rect(image, self.theme.GRID, image.get_rect(), 1)
        return image
