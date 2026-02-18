import subprocess
import threading
from typing import Callable, List

from gun_os.config.settings import settings
from gun_os.io.wake.detector import WakeWordDetector
from gun_os.utils.logging import logger


class PorcupineWakeWordDetector(WakeWordDetector):
    """Adapter that shells out to Porcupine demo binary.

    Expects `GUN_PORCUPINE_BIN` in PATH or env and keyword files specified in `GUN_PORCUPINE_KEYWORDS`.
    Detection is inferred from stdout lines containing the keyword name.
    """

    def __init__(self, on_detect: Callable[[], None]) -> None:
        super().__init__(wake_word=','.join(settings.audio.porcupine_keywords), on_detect=on_detect)
        self.binary = settings.audio.porcupine_binary
        self.keywords = settings.audio.porcupine_keywords
        self._proc: subprocess.Popen | None = None
        self._thread: threading.Thread | None = None

    def start(self) -> None:  # pragma: no cover - integration heavy
        if self._proc:
            return
        cmd = [self.binary]
        for kw in self.keywords:
            cmd.extend(['-k', kw])
        logger.info('Starting Porcupine wake detector: %s', ' '.join(cmd))
        try:
            self._proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        except FileNotFoundError:
            logger.error('Porcupine binary not found: %s', self.binary)
            return

        def _watch() -> None:
            assert self._proc and self._proc.stdout
            for line in self._proc.stdout:
                if any(kw in line.lower() for kw in self.keywords):
                    logger.info('Wake word detected')
                    self.on_detect()
            logger.info('Porcupine process ended')

        self._thread = threading.Thread(target=_watch, daemon=True)
        self._thread.start()

    def stop(self) -> None:  # pragma: no cover
        if self._proc:
            self._proc.terminate()
            self._proc = None
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1)
            self._thread = None
