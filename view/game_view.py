"""Игровой экран. Только читает модель."""
import pygame

from model.game import GameState
from view.cell_painter import CellPainter
from view.panel_painter import PanelPainter
from view.result_painter import ResultPainter


class GameView:
    MIN_WIDTH = 240
    PANEL_PADDING = 8

    def __init__(self, theme, translator):
        self.theme = theme
        self.results = ResultPainter(theme, translator)
        self.panel = PanelPainter(theme)
        self.cells = None

    def draw(self, surface, game, layout, cursor, result=None,
             best=None, new_record: bool = False) -> None:
        if self.cells is None or self.cells.size != layout.cell_size:
            self.cells = CellPainter(self.theme, layout.cell_size)
        surface.fill(self.theme.FACE)
        self._draw_panel(surface, game, layout)
        board = game.board
        for row in range(board.height):
            for column in range(board.width):
                cell = (column, row)
                surface.blit(self._image(game, cell), layout.cell_rect(cell))
        pygame.draw.rect(surface, self.theme.BLACK, layout.cell_rect(cursor),
                         max(2, layout.cell_size // 15))
        if result is not None:
            width, height = layout.window_size
            area = (0, layout.panel_height, width, height - layout.panel_height)
            self.results.draw(surface, area, result, best, new_record)

    def _draw_panel(self, surface, game, layout) -> None:
        pad = self.PANEL_PADDING
        top = (layout.panel_height - self.panel.DIGIT_HEIGHT - 4) // 2
        self.panel.draw_counter(surface, game.mines_left, pad, top)
        right = layout.window_size[0] - pad - self.panel.counter_width()
        self.panel.draw_counter(surface, game.elapsed(), right, top)
        self.panel.draw_smiley(surface, layout.smiley_rect,
                               game.state == GameState.WON,
                               game.state == GameState.LOST)

    def _image(self, game, cell):
        board, images = game.board, self.cells
        lost = game.state == GameState.LOST
        if board.is_flagged(cell):
            return images.wrong_flag if lost and not board.is_mine(cell) else images.flag
        if board.is_open(cell):
            if board.is_mine(cell):
                return images.exploded if cell == board.exploded else images.mine
            return images.numbers[board.number(cell)]
        return images.mine if lost and board.is_mine(cell) else images.closed
