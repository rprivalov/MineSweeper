"""Управление игровым экраном (пока только выход)."""
import pygame


class GameController:
    BACK = "back"
    QUIT = "quit"

    def handle_event(self, event):
        """Возвращает BACK, QUIT или None."""
        if event.type == pygame.QUIT:
            return self.QUIT
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return self.BACK
        return None
