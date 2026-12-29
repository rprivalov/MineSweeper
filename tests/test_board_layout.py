"""Тесты геометрии поля (кейс 16)."""
from model.board_layout import BoardLayout


def test_point_to_cell_and_back():
    layout = BoardLayout(9, 9, 30, panel_height=60, min_width=240)
    assert layout.window_size == (270, 330)
    assert layout.cell_rect((2, 1)) == (60, 90, 30, 30)
    assert layout.cell_at((60, 90)) == (2, 1)
    assert layout.cell_at((89, 119)) == (2, 1)


def test_outside_of_field():
    layout = BoardLayout(9, 9, 30, panel_height=60, min_width=240)
    for point in ((10, 59), (-1, 100), (270, 100), (10, 330)):
        assert layout.cell_at(point) is None


def test_narrow_field_is_centred():
    layout = BoardLayout(2, 2, 30, panel_height=60, min_width=240)
    assert layout.window_size == (240, 120)
    assert layout.cell_rect((0, 0)) == (90, 60, 30, 30)
    assert layout.cell_at((89, 60)) is None


def test_smiley_is_inside_panel():
    layout = BoardLayout(9, 9, 30, panel_height=60, min_width=240)
    x, y, width, height = layout.smiley_rect
    assert x + width // 2 == 135
    assert 0 <= y and y + height <= 60
