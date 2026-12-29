"""Рекорды стандартных уровней в JSON."""
import json
from pathlib import Path

from model.levels import Level


class HighscoreStore:
    def __init__(self, path):
        self.path = Path(path)
        self.save_failed = False

    def load(self) -> dict:
        """Только записи с числовым временем; испорченный файл читается как пустой."""
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}
        if not isinstance(data, dict):
            return {}
        return {name: record for name, record in data.items()
                if isinstance(record, dict)
                and type(record.get("time")) in (int, float)}

    def best(self, level: Level):
        """Рекорд уровня или None."""
        return self.load().get(level.value)

    def submit(self, level: Level, result) -> bool:
        """Записывает победу, если она быстрее рекорда; True для нового рекорда."""
        self.save_failed = False
        if not result.won or level == Level.CUSTOM:
            return False
        records = self.load()
        best = records.get(level.value)
        if best is not None and result.time >= best["time"]:
            return False
        records[level.value] = {
            "time": result.time, "bbbv": result.bbbv,
            "bbbv_per_sec": round(result.bbbv_per_sec, 2),
            "efficiency": round(result.efficiency, 1),
        }
        try:
            self.path.write_text(json.dumps(records, indent=2), encoding="utf-8")
        except OSError:
            self.save_failed = True
        return True
