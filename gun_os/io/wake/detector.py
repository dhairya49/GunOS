from typing import Callable


class WakeWordDetector:
    """Stub wake word detector; replace with Porcupine/Snowboy/etc."""

    def __init__(self, wake_word: str, on_detect: Callable[[], None]) -> None:
        self.wake_word = wake_word
        self.on_detect = on_detect

    def start(self) -> None:  # pragma: no cover - stub
        # In a real implementation, audio stream runs and triggers on_detect
        pass

    def stop(self) -> None:  # pragma: no cover - stub
        pass
