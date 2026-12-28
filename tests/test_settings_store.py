"""Тесты файла настроек (кейсы 12-13)."""
import json

import pytest

from model.levels import Level
from model.settings import Settings
from model.settings_store import SettingsStore


def test_save_and_load(tmp_path):
    store = SettingsStore(tmp_path / "config.json")
    saved = Settings(level=Level.CUSTOM, cell_size=45, width=20, height=12,
                     mines=33, chord="both", language="de")
    store.save(saved)
    assert store.load().to_dict() == saved.to_dict()


@pytest.mark.parametrize("content", [None, "{broken", "[1, 2]"])
def test_missing_or_broken_file(tmp_path, content):
    path = tmp_path / "config.json"
    if content is not None:
        path.write_text(content, encoding="utf-8")
    assert SettingsStore(path).load().to_dict() == Settings().to_dict()


def test_wrong_values_fall_back_to_defaults(tmp_path):
    path = tmp_path / "config.json"
    path.write_text(json.dumps({
        "level": "custom", "cell_size": "big", "width": 500, "height": 12,
        "mines": True, "chord": "middle", "language": "xx",
    }), encoding="utf-8")
    s = SettingsStore(path).load()
    assert (s.cell_size, s.width, s.height, s.mines) == (30, 9, 12, 10)
    assert (s.chord, s.language) == ("left", "en")


def test_standard_level_ignores_saved_field(tmp_path):
    path = tmp_path / "config.json"
    path.write_text(json.dumps({"level": "expert", "width": 5, "mines": 1}),
                    encoding="utf-8")
    s = SettingsStore(path).load()
    assert (s.width, s.height, s.mines) == (30, 16, 99)
