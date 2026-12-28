"""Тесты пределов экрана (кейсы 9-11)."""
from model.levels import Level
from model.screen_limits import ScreenLimits
from model.settings import Settings


def test_full_hd_field_limits():
    limits = ScreenLimits(1920, 1080)
    s = Settings()
    s.set_level(Level.CUSTOM)
    for _ in range(20):
        s.change("width", 1, limits, fast=True)
        s.change("height", 1, limits, fast=True)
    assert (s.width, s.height) == (100, 61)


def test_cell_size_does_not_depend_on_screen():
    limits = ScreenLimits(1280, 720)
    s = Settings(cell_size=55)
    s.set_level(Level.EXPERT)
    for _ in range(20):
        s.change("cell_size", 1, limits)
    assert s.cell_size == 90


def test_fit_keeps_cell_size():
    s = Settings(level=Level.EXPERT, cell_size=57)
    s.fit_to(ScreenLimits(1280, 720))
    assert (s.cell_size, s.width, s.height) == (57, 30, 16)


def test_fit_shrinks_only_custom_field():
    s = Settings(level=Level.CUSTOM, width=100, height=100, mines=9999)
    s.fit_to(ScreenLimits(1280, 720))
    assert (s.cell_size, s.width, s.height) == (30, 84, 37)
    assert s.mines == 84 * 37 - 1
