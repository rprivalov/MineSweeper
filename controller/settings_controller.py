"""Управление экраном настроек."""
import pygame

from controller.action import Action


class SettingsController:
    ROWS = ("level", "cell_size", "width", "height", "mines", "chord",
            "theme", "language", "start")
    START = Action.START
    QUIT = Action.QUIT

    def __init__(self, settings, limits, view=None):
        self.settings = settings
        self.limits = limits
        self.view = view
        self.selected = 0

    def handle_event(self, event):
        """Возвращает START, QUIT или None."""
        if event.type == pygame.QUIT:
            return self.QUIT
        if event.type == pygame.KEYDOWN:
            return self._handle_key(event)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self._handle_click(event.pos)
        return None

    def _handle_key(self, event):
        if event.key == pygame.K_ESCAPE:
            return self.QUIT
        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            return self.START
        if event.key == pygame.K_SPACE and self.ROWS[self.selected] == "start":
            return self.START
        if event.key in (pygame.K_UP, pygame.K_DOWN):
            step = 1 if event.key == pygame.K_DOWN else -1
            self.selected = (self.selected + step) % len(self.ROWS)
        elif event.key in (pygame.K_LEFT, pygame.K_RIGHT):
            self._change(1 if event.key == pygame.K_RIGHT else -1,
                         bool(event.mod & pygame.KMOD_SHIFT))
        return None

    def _handle_click(self, position):
        hit = self.view.hit(position) if self.view else None
        if hit is None:
            return None
        self.selected, direction = hit
        if self.ROWS[self.selected] == "start":
            return self.START
        self._change(direction, bool(pygame.key.get_mods() & pygame.KMOD_SHIFT))
        return None

    def _change(self, direction: int, fast: bool) -> None:
        name = self.ROWS[self.selected]
        if name != "start":
            self.settings.change(name, direction, self.limits, fast)
