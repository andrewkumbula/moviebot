from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional


@dataclass(frozen=True)
class WizardStep:
    key: str
    title: str
    options: List[str]


WIZARD_STEPS: List[WizardStep] = [
    WizardStep("mood", "Настроение", ["лёгкое", "напряжённое", "умное", "романтика", "семейное"]),
    WizardStep(
        "genre",
        "Жанр",
        ["комедия", "драма", "триллер", "фантастика", "боевик", "ужасы", "детектив", "анимация"],
    ),
    WizardStep("duration", "Длительность", ["до 90", "90–120", "120–150", "150+"]),
    WizardStep("era", "Эпоха", ["новинки", "2010–2020", "2000–2010", "классика"]),
    WizardStep("age", "Возраст", ["без 18+", "можно 18+", "детям"]),
    WizardStep("platform", "Платформа", ["Netflix", "HBO", "Prime", "Apple TV+", "Кинотеатр"]),
    WizardStep("count", "Количество рекомендаций", ["3", "5", "7"]),
]


def step_by_key(key: str) -> Optional[WizardStep]:
    for step in WIZARD_STEPS:
        if step.key == key:
            return step
    return None
