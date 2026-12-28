"""Тесты масштаба поля (кейсы 18-22)."""
import pytest

from model.display_scale import DisplayScale
from model.levels import Level
from model.screen_limits import ScreenLimits
from model.settings import Settings

WINDOW = (640, 520)


def scale(screen_width=1920, screen_height=1080):
    return DisplayScale(ScreenLimits(screen_width, screen_height), WINDOW)


@pytest.mark.parametrize("chosen, shown", [(15, 51), (30, 51), (70, 70)])
def test_small_field_grows_to_settings_window(chosen, shown):
    assert scale().cell_size(Settings(cell_size=chosen)) == shown


@pytest.mark.parametrize("screen, shown", [((1920, 1080), 57), ((1536, 864), 44)])
def test_big_field_shrinks_to_screen(screen, shown):
    settings = Settings(level=Level.EXPERT, cell_size=57)
    assert scale(*screen).cell_size(settings) == shown


def test_medium_field_keeps_size():
    assert scale().cell_size(Settings(level=Level.INTERMEDIATE)) == 30


def test_scale_does_not_change_settings():
    settings = Settings()
    before = settings.to_dict()
    scale().cell_size(settings)
    assert settings.to_dict() == before


def test_grown_cell_is_capped():
    settings = Settings(level=Level.CUSTOM, width=1, height=2, mines=1)
    assert scale().cell_size(settings) == 90
