from typing import Any, Dict


class Intent:
    def __init__(self, name: str, slots: Dict[str, Any] | None = None) -> None:
        self.name = name
        self.slots = slots or {}


class IntentParser:
    """Very small rule-based intent parser placeholder."""

    def parse(self, text: str) -> Intent:
        text_lower = text.lower()
        if text_lower.startswith('run '):
            return Intent(name='run_command', slots={'command': text_lower.replace('run ', '', 1)})
        if 'search' in text_lower:
            return Intent(name='web_search', slots={'query': text})
        return Intent(name='chat', slots={'text': text})
