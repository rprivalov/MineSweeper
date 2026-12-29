"""Тест переключения экранов (кейс 21)."""
import pygame
import pytest

from controller.app import App


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    application = App(tmp_path, "test")
    application.prepare((1920, 1080))
    yield application
    pygame.quit()


def key(code):
    return pygame.event.Event(pygame.KEYDOWN, key=code, mod=0)


def test_screens(app, tmp_path):
    assert not app.in_game
    assert app.dispatch(key(pygame.K_RETURN))
    assert app.in_game
    app.draw()
    assert app.dispatch(key(pygame.K_ESCAPE))
    assert not app.in_game
    app.draw()
    assert app.dispatch(key(pygame.K_ESCAPE)) is False
    assert (tmp_path / "minesweeper_config.json").exists()


def test_quit_from_game(app):
    app.dispatch(key(pygame.K_RETURN))
    assert app.dispatch(pygame.event.Event(pygame.QUIT)) is False


def test_save_error_is_reported(app, tmp_path, capsys):
    app.store.path = tmp_path / "missing" / "config.json"
    assert app.dispatch(pygame.event.Event(pygame.QUIT)) is False
    assert "Не удалось сохранить настройки" in capsys.readouterr().err
