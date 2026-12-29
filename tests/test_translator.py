"""Тесты переводов (кейс 14)."""
import json
from pathlib import Path

from model.translator import Translator

I18N = Path(__file__).resolve().parents[1] / "minesweeper_i18n.json"


def test_six_languages_have_same_keys():
    data = json.loads(I18N.read_text(encoding="utf-8"))
    assert set(data) == {"en", "ru", "fr", "de", "es", "it"}
    assert all(set(texts) == set(data["en"]) for texts in data.values())
    assert data["en"]


def test_fallback_to_english_and_key(tmp_path):
    path = tmp_path / "i18n.json"
    path.write_text(json.dumps({"en": {"start": "Start"}, "ru": {}}),
                    encoding="utf-8")
    translator = Translator(path, "ru")
    assert translator.tr("start") == "Start"
    assert translator.tr("unknown") == "unknown"


def test_change_language(tmp_path):
    path = tmp_path / "i18n.json"
    path.write_text(json.dumps({"en": {"start": "Start"},
                                "ru": {"start": "Старт"}}), encoding="utf-8")
    translator = Translator(path)
    translator.set_language("ru")
    assert translator.tr("start") == "Старт"


def test_missing_file(tmp_path):
    assert Translator(tmp_path / "none.json").tr("start") == "start"


def test_wrong_section_type(tmp_path):
    path = tmp_path / "i18n.json"
    path.write_text('{"en": []}', encoding="utf-8")
    assert Translator(path).tr("title") == "title"
