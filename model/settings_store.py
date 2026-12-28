"""Хранение настроек в JSON."""
import json
from pathlib import Path

from model.settings import Settings


class SettingsStore:
    def __init__(self, path):
        self.path = Path(path)

    def load(self) -> Settings:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return Settings()
        return Settings.from_dict(data)

    def save(self, settings: Settings) -> bool:
        """Возвращает False, если файл записать не удалось."""
        try:
            self.path.write_text(json.dumps(settings.to_dict(), indent=2),
                                 encoding="utf-8")
        except OSError:
            return False
        return True
