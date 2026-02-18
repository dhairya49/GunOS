from collections import deque
from typing import Deque, List, Tuple

from gun_os.config.settings import settings


class ConversationBuffer:
    def __init__(self, max_turns: int | None = None) -> None:
        self.max_turns = max_turns or settings.memory.max_conversation_turns
        self.buffer: Deque[Tuple[str, str]] = deque(maxlen=self.max_turns)

    def add_turn(self, speaker: str, text: str) -> None:
        self.buffer.append((speaker, text))

    def get_history(self) -> List[Tuple[str, str]]:
        return list(self.buffer)

    def clear(self) -> None:
        self.buffer.clear()
