from abc import ABC, abstractmethod
from typing import Iterable


class SpeechToText(ABC):
    @abstractmethod
    def transcribe(self, audio_stream: Iterable[bytes]) -> str:
        ...
