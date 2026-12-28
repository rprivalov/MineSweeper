"""Тесты настроек: уровни, границы, шаги (кейсы 1-8)."""
import pytest

from model.levels import Level
from model.screen_limits import ScreenLimits
from model.settings import Settings


@pytest.fixture
def limits():
    return ScreenLimits(1920, 1080)


@pytest.fixture
def custom():
    settings = Settings()
    settings.set_level(Level.CUSTOM)
    return settings


def field(settings):
    return settings.width, settings.height, settings.mines


def test_defaults():
    s = Settings()
    assert s.level == Level.BEGINNER
    assert field(s) == (9, 9, 10)
    assert (s.cell_size, s.chord, s.language) == (30, "left", "en")


@pytest.mark.parametrize("level, expected", [
    (Level.BEGINNER, (9, 9, 10)),
    (Level.INTERMEDIATE, (16, 16, 40)),
    (Level.EXPERT, (30, 16, 99)),
])
def test_standard_levels(level, expected):
    s = Settings()
    s.set_level(level)
    assert field(s) == expected


def test_custom_resets_only_field():
    s = Settings(cell_size=40, chord="both", language="ru")
    s.set_level(Level.EXPERT)
    s.set_level(Level.CUSTOM)
    assert field(s) == (9, 9, 10)
    assert (s.cell_size, s.chord, s.language) == (40, "both", "ru")


def test_level_cycles(limits):
    s = Settings()
    s.change("level", -1, limits)
    assert s.level == Level.CUSTOM
    s.change("level", 1, limits)
    assert s.level == Level.BEGINNER


@pytest.mark.parametrize("name", ["width", "height", "mines"])
def test_standard_level_is_locked(limits, name):
    s = Settings()
    s.change(name, 1, limits)
    assert field(s) == (9, 9, 10)


def test_cell_size_range(limits):
    s = Settings()
    for _ in range(30):
        s.change("cell_size", 1, limits)
    assert s.cell_size == 90
    for _ in range(30):
        s.change("cell_size", -1, limits)
    assert s.cell_size == 15


@pytest.mark.parametrize("name", ["width", "height"])
def test_side_lower_bound(limits, custom, name):
    for _ in range(3):
        custom.change(name, -1, limits, fast=True)
    assert getattr(custom, name) == 1


def test_field_has_at_least_two_cells(limits, custom):
    for name in ("width", "height", "width", "height"):
        custom.change(name, -1, limits, fast=True)
    assert custom.width * custom.height == 2
    assert custom.mines == 1


def test_mines_range(limits, custom):
    for _ in range(20):
        custom.change("mines", 1, limits, fast=True)
    assert custom.mines == 9 * 9 - 1
    for _ in range(20):
        custom.change("mines", -1, limits, fast=True)
    assert custom.mines == 1


def test_mines_shrink_with_field(limits, custom):
    for _ in range(10):
        custom.change("mines", 1, limits, fast=True)
    custom.change("height", -1, limits)
    assert custom.mines == 9 * 8 - 1


def test_fast_step_is_ten_times_bigger(limits, custom):
    custom.change("width", 1, limits, fast=True)
    custom.change("mines", 1, limits, fast=True)
    custom.change("cell_size", 1, limits, fast=True)
    assert (custom.width, custom.mines, custom.cell_size) == (19, 20, 80)


def test_chord_and_language_cycle(limits):
    s = Settings()
    s.change("chord", 1, limits)
    assert s.chord == "both"
    s.change("chord", 1, limits)
    assert s.chord == "left"
    s.change("language", -1, limits)
    assert s.language == "it"
