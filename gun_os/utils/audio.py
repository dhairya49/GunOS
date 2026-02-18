import math
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Optional

from gun_os.config.settings import settings
from gun_os.utils.logging import logger


class BeepPlayer:
    def __init__(self, path: Optional[Path] = None) -> None:
        self.path = path or settings.audio.confirmation_beep_path

    def play(self) -> None:  # pragma: no cover - side effect
        if self.path and self.path.exists():
            self._play_file(self.path)
            return
        try:
            wav_path = self._generate_beep()
            self._play_file(wav_path)
        except Exception as exc:  # pylint: disable=broad-except
            logger.warning('Beep playback failed: %s', exc)

    def _play_file(self, path: Path) -> None:
        player = self._find_player()
        if not player:
            logger.info('No audio player found; skipping beep (%s)', path)
            return
        subprocess.run([player, str(path)], check=False)

    def _find_player(self) -> str | None:
        for candidate in ['afplay', 'paplay', 'aplay', 'play']:
            if shutil.which(candidate):
                return candidate
        return None

    def _generate_beep(self) -> Path:
        import wave
        import struct

        duration = 0.15
        freq = 880
        sample_rate = 16000
        amplitude = 32767

        samples = int(duration * sample_rate)
        fd, path_str = tempfile.mkstemp(suffix='.wav')
        os.close(fd)
        path = Path(path_str)
        with wave.open(path, 'w') as wav_file:
            wav_file.setparams((1, 2, sample_rate, samples, 'NONE', 'not compressed'))
            for i in range(samples):
                value = int(amplitude * math.sin(2 * math.pi * freq * (i / sample_rate)))
                wav_file.writeframes(struct.pack('<h', value))
        return path
