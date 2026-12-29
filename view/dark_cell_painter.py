"""Клетки тёмной темы: скруглённые плитки без объёмных рамок."""
import pygame

from view.cell_painter import CellPainter


class DarkCellPainter(CellPainter):
    def _raised(self):
        return self._flat(self.theme.CLOSED)

    def _flat(self, color):
        image = pygame.Surface((self.size, self.size))
        image.fill(self.theme.BACKGROUND)
        gap = max(1, self.size // 20)
        pygame.draw.rect(image, color, image.get_rect().inflate(-gap, -gap),
                         border_radius=self.theme.corner(self.size))
        return image
