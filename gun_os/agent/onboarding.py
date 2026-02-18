import json
from pathlib import Path
from typing import List

from gun_os.config.settings import settings
from gun_os.utils.logging import logger


DEFAULT_QUESTIONS: List[str] = [
    "How do you pronounce your name?",
    "What time zone are you in?",
    "What is your typical daily schedule?",
    "What apps or tools do you use most often?",
    "Preferred news or info sources?",
    "Any topics you want me to avoid unless asked?",
    "How formal or casual should I sound?",
    "How should I confirm actions that make changes?",
    "Do you prefer brief or detailed responses?",
    "Any recurring tasks I should remember?",
    "What directories should be treated as your documents?",
    "What directories are off-limits?",
    "What is your preferred wake mode (toggle/always-on/ptt)?",
    "Should I adapt to your voice over time?",
]


class OnboardingManager:
    def __init__(self, profile_path: Path | None = None, flag_path: Path | None = None) -> None:
        self.profile_path = profile_path or settings.memory.profile_path
        self.flag_path = flag_path or settings.memory.onboarding_asked_flag
        self.profile_path.parent.mkdir(parents=True, exist_ok=True)
        self.flag_path.parent.mkdir(parents=True, exist_ok=True)

    def needs_onboarding(self) -> bool:
        return not self.flag_path.exists()

    def get_questions(self) -> List[str]:
        return DEFAULT_QUESTIONS

    def record_answers(self, answers: dict[str, str]) -> None:
        with self.profile_path.open('w', encoding='utf-8') as f:
            json.dump(answers, f, indent=2)
        self.flag_path.touch()
        logger.info('Onboarding profile saved at %s', self.profile_path)
