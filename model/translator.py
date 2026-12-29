"""Переводы надписей."""
import json
from pathlib import Path


class Translator:
    DEFAULT_LANGUAGE = "en"

    def __init__(self, path, language: str = DEFAULT_LANGUAGE):
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = {}
        if not isinstance(data, dict):
            data = {}
        self.texts = {name: section for name, section in data.items()
                      if isinstance(section, dict)}
        self.language = language

    def set_language(self, language: str) -> None:
        self.language = language

    def tr(self, key: str) -> str:
        """Текст на выбранном языке, иначе английский, иначе сам ключ."""
        fallback = self.texts.get(self.DEFAULT_LANGUAGE, {}).get(key, key)
        return self.texts.get(self.language, {}).get(key, fallback)
