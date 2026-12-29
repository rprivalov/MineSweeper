"""Тесты итогов и файла рекордов (кейсы 11-15, 18)."""
import json
from pathlib import Path

import pytest

from model.highscore_store import HighscoreStore
from model.levels import Level
from model.result import GameResult

ROOT = Path(__file__).resolve().parents[1]


def win(time, bbbv=10, clicks=8):
    return GameResult(time=time, bbbv=bbbv, clicks=clicks, won=True)


def test_result_speed_and_efficiency():
    result = win(4.0)
    assert result.bbbv_per_sec == pytest.approx(2.5)
    assert result.efficiency == pytest.approx(125.0)


def test_result_zero_time():
    assert win(0.0, bbbv=1, clicks=1).bbbv_per_sec == pytest.approx(100.0)


def test_lost_result():
    result = GameResult(time=3.5, bbbv=10, clicks=4, won=False)
    assert (result.time, result.bbbv) == (3.5, 10)
    assert result.bbbv_per_sec is None
    assert result.efficiency is None


def test_record_saved_and_loaded(tmp_path):
    path = tmp_path / "scores.json"
    assert HighscoreStore(path).submit(Level.BEGINNER, win(12.34))
    best = HighscoreStore(path).best(Level.BEGINNER)
    assert best == {"time": 12.34, "bbbv": 10,
                    "bbbv_per_sec": 0.81, "efficiency": 125.0}


def test_only_faster_time_replaces(tmp_path):
    store = HighscoreStore(tmp_path / "scores.json")
    store.submit(Level.EXPERT, win(100.0))
    assert not store.submit(Level.EXPERT, win(100.0))
    assert not store.submit(Level.EXPERT, win(150.0))
    assert store.submit(Level.EXPERT, win(99.99))
    assert store.best(Level.EXPERT)["time"] == 99.99


def test_levels_are_independent_and_custom_is_not_saved(tmp_path):
    path = tmp_path / "scores.json"
    store = HighscoreStore(path)
    store.submit(Level.BEGINNER, win(10.0))
    assert store.best(Level.INTERMEDIATE) is None
    assert not store.submit(Level.CUSTOM, win(1.0))
    assert store.best(Level.CUSTOM) is None
    assert list(json.loads(path.read_text(encoding="utf-8"))) == ["beginner"]


def test_lost_game_is_not_a_record(tmp_path):
    store = HighscoreStore(tmp_path / "scores.json")
    lost = GameResult(time=1.0, bbbv=10, clicks=1, won=False)
    assert not store.submit(Level.BEGINNER, lost)
    assert store.best(Level.BEGINNER) is None


@pytest.mark.parametrize("content", [
    None, "{broken", "[1, 2]", '{"beginner": 5}',
    '{"beginner": {"time": "fast"}}',
])
def test_missing_or_broken_file(tmp_path, content):
    path = tmp_path / "scores.json"
    if content is not None:
        path.write_text(content, encoding="utf-8")
    store = HighscoreStore(path)
    assert store.best(Level.BEGINNER) is None
    assert store.submit(Level.BEGINNER, win(20.0))


def test_write_error_does_not_raise(tmp_path):
    HighscoreStore(tmp_path).submit(Level.BEGINNER, win(20.0))  # путь это папка


def test_result_texts_exist():
    data = json.loads(
        (ROOT / "minesweeper_i18n.json").read_text(encoding="utf-8"))
    keys = {"result_time", "bbbv", "bbbv_speed", "efficiency",
            "record", "new_record"}
    assert all(keys <= set(texts) for texts in data.values())
