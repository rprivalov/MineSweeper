"""Окно итогов поверх поля."""
import pygame


class ResultPainter:
    MAX_FONT, MIN_FONT = 24, 8
    PADDING = 8
    ALPHA = 225
    NO_VALUE = "—"

    def __init__(self, theme, translator):
        self.theme = theme
        self.translator = translator
        self._fonts = {}

    def draw(self, surface, area: tuple, result, best, new_record: bool) -> None:
        area = pygame.Rect(area)
        lines = self._lines(result, best, new_record)
        size = (area.height - 2 * self.PADDING) // len(lines)
        font = self._font(max(self.MIN_FONT, min(size, self.MAX_FONT)))
        images = [font.render(line, True, self.theme.RESULT_TEXT)
                  for line in lines]
        width = max(image.get_width() for image in images) + 2 * self.PADDING
        height = sum(image.get_height() for image in images) + 2 * self.PADDING
        box = pygame.Surface((width, height))
        box.fill(self.theme.RESULT_BOX)
        pygame.draw.rect(box, self.theme.RESULT_BORDER, box.get_rect(), 2)
        top = self.PADDING
        for image in images:
            box.blit(image, image.get_rect(midtop=(width // 2, top)))
            top += image.get_height()
        scale = min(1, area.width / width, area.height / height)
        if scale < 1:  # очень маленькое окно
            box = pygame.transform.smoothscale(
                box, (int(width * scale), int(height * scale)))
        box.set_alpha(self.ALPHA)
        surface.blit(box, box.get_rect(center=area.center))

    def _lines(self, result, best, new_record: bool) -> list:
        tr = self.translator.tr
        speed, efficiency = result.bbbv_per_sec, result.efficiency
        lines = [
            f"{tr('result_time')}: {result.time:.2f}",
            f"{tr('bbbv')}: {result.bbbv}",
            f"{tr('bbbv_speed')}: "
            + (self.NO_VALUE if speed is None else f"{speed:.2f}"),
            f"{tr('efficiency')}: "
            + (self.NO_VALUE if efficiency is None else f"{efficiency:.0f} %"),
        ]
        if new_record:
            lines.append(tr("new_record"))
        elif best is not None:
            lines.append(f"{tr('record')}: {best['time']:.2f}")
        return lines

    def _font(self, size: int):
        if size not in self._fonts:
            self._fonts[size] = pygame.font.SysFont("arial", size)
        return self._fonts[size]
