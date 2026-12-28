"""Уровни сложности."""
from enum import Enum


class Level(Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    EXPERT = "expert"
    CUSTOM = "custom"

    @property
    def preset(self) -> tuple:
        """Ширина, высота и число мин уровня."""
        return {
            Level.BEGINNER: (9, 9, 10),
            Level.INTERMEDIATE: (16, 16, 40),
            Level.EXPERT: (30, 16, 99),
            Level.CUSTOM: (9, 9, 10),
        }[self]
