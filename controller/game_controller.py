"""Управление игрой мышью и клавиатурой."""
import pygame

from controller.action import Action


class GameController:
    LEFT, RIGHT = 1, 3
    ARROWS = {
        pygame.K_LEFT: (-1, 0), pygame.K_RIGHT: (1, 0),
        pygame.K_UP: (0, -1), pygame.K_DOWN: (0, 1),
    }

    def __init__(self, game, layout, chord_mode: str):
        self.game = game
        self.layout = layout
        self.chord_mode = chord_mode  # "left" или "both"
        self.cursor = (0, 0)
        self._held = set()
        self._smiley_pressed = False
        self._gesture = self._gesture_done = False
        self._right_on_open = False
        self.result_hidden = False

    def handle_event(self, event):
        """Возвращает Action или None."""
        if event.type == pygame.QUIT:
            return Action.QUIT
        if event.type == pygame.KEYDOWN:
            return self._handle_key(event.key)
        if event.type == pygame.MOUSEMOTION:
            self._move_to(event.pos)
        elif event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            if event.button in (self.LEFT, self.RIGHT):
                if event.type == pygame.MOUSEBUTTONDOWN:
                    self._press(event.pos, event.button)
                else:
                    self._release(event.pos, event.button)
        return None

    def _handle_key(self, key):
        if key == pygame.K_ESCAPE:
            return Action.BACK
        if key in self.ARROWS:
            step_x, step_y = self.ARROWS[key]
            board = self.game.board
            column, row = self.cursor
            self.cursor = (max(0, min(column + step_x, board.width - 1)),
                           max(0, min(row + step_y, board.height - 1)))
        elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            if self.game.over:
                self.result_hidden = True
            elif self.game.board.is_open(self.cursor):
                self.game.chord(self.cursor)
            else:
                self.game.open(self.cursor)
        elif key == pygame.K_SPACE:
            if self.game.over:
                self._new_game()
            else:
                self.game.toggle_flag(self.cursor)
        return None

    def _new_game(self) -> None:
        self.game.new_game()
        self.result_hidden = False

    def _move_to(self, position):
        cell = self.layout.cell_at(position)
        if cell is not None:
            self.cursor = cell
        return cell

    def _on_smiley(self, position) -> bool:
        return pygame.Rect(self.layout.smiley_rect).collidepoint(position)

    def _press(self, position, button: int) -> None:
        self._held.add(button)
        cell = self._move_to(position)
        if button == self.LEFT:
            self._smiley_pressed = self._on_smiley(position)
        if self.chord_mode == "both" and len(self._held) == 2:
            self._gesture = True
        elif button == self.RIGHT and cell is not None:
            # на открытой клетке ПКМ может быть началом аккорда: считаем позже
            self._right_on_open = (self.chord_mode == "both"
                                   and self.game.board.is_open(cell))
            if not self._right_on_open:
                self.game.toggle_flag(cell)

    def _release(self, position, button: int) -> None:
        if button not in self._held:  # нажатие было в другом окне
            return
        self._held.discard(button)
        cell = self._move_to(position)
        if self._gesture:
            if not self._gesture_done and cell is not None:
                self.game.chord(cell)
            self._gesture_done = True
            if not self._held:
                self._gesture = self._gesture_done = False
                self._right_on_open = False
        elif button == self.LEFT:
            self._left_click(position, cell)
        elif self._right_on_open:
            self._right_on_open = False
            self.game.miss()

    def _left_click(self, position, cell) -> None:
        if self._smiley_pressed:
            if self._on_smiley(position) and self.game.over:
                self._new_game()
        elif cell is not None:
            if self.game.over:
                self.result_hidden = True
            elif not self.game.board.is_open(cell):
                self.game.open(cell)
            elif self.chord_mode == "left":
                self.game.chord(cell)
            else:
                self.game.miss()
