"""Изображения клеток одного размера."""
import pygame


class CellPainter:
    def __init__(self, theme, size: int):
        self.theme = theme
        self.size = size
        font = pygame.font.SysFont("arial", max(8, size * 3 // 4), bold=True)
        self.closed = self._raised()
        self.opened = self._flat(theme.FACE)
        self.flag = self._with_flag(self.closed.copy())
        self.mine = self._with_mine(self._flat(theme.FACE))
        self.exploded = self._with_mine(self._flat(theme.EXPLODED))
        self.wrong_flag = self._with_cross(self.flag.copy())
        self.numbers = {0: self.opened}
        for number, color in theme.NUMBERS.items():
            image = self._flat(theme.FACE)
            label = font.render(str(number), True, color)
            image.blit(label, label.get_rect(center=image.get_rect().center))
            self.numbers[number] = image

    def _raised(self):
        """Ненажатая кнопка: светлые верх и лево, тёмные низ и право."""
        image = pygame.Surface((self.size, self.size))
        rect = image.get_rect()
        edge = max(2, self.size // 10)
        image.fill(self.theme.DARK)
        pygame.draw.polygon(image, self.theme.LIGHT,
                            (rect.topleft, rect.topright, rect.bottomleft))
        pygame.draw.rect(image, self.theme.FACE, rect.inflate(-2 * edge, -2 * edge))
        return image

    def _flat(self, color):
        image = pygame.Surface((self.size, self.size))
        image.fill(color)
        pygame.draw.rect(image, self.theme.DARK, image.get_rect(), 1)
        return image

    def _points(self, *points) -> list:
        """Точки в долях клетки переводит в пиксели."""
        return [(x * self.size, y * self.size) for x, y in points]

    def _with_flag(self, image):
        width = max(1, self.size // 15)
        pygame.draw.line(image, self.theme.BLACK,
                         *self._points((0.56, 0.22), (0.56, 0.76)), width)
        pygame.draw.polygon(image, self.theme.FLAG, self._points(
            (0.58, 0.20), (0.22, 0.34), (0.58, 0.50)))
        pygame.draw.line(image, self.theme.BLACK,
                         *self._points((0.30, 0.78), (0.76, 0.78)), 2 * width)
        return image

    def _with_mine(self, image):
        width = max(1, self.size // 15)
        centre = self._points((0.5, 0.5))[0]
        for start, end in (((0.5, 0.16), (0.5, 0.84)), ((0.16, 0.5), (0.84, 0.5)),
                           ((0.26, 0.26), (0.74, 0.74)), ((0.26, 0.74), (0.74, 0.26))):
            pygame.draw.line(image, self.theme.BLACK,
                             *self._points(start, end), width)
        pygame.draw.circle(image, self.theme.BLACK, centre, self.size * 0.24)
        pygame.draw.circle(image, self.theme.LIGHT,
                           self._points((0.42, 0.42))[0], self.size * 0.06)
        return image

    def _with_cross(self, image):
        width = max(2, self.size // 12)
        for start, end in (((0.18, 0.18), (0.82, 0.82)), ((0.18, 0.82), (0.82, 0.18))):
            pygame.draw.line(image, self.theme.BLACK,
                             *self._points(start, end), width)
        return image
