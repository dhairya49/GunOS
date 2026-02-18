import subprocess
import tempfile
from pathlib import Path
from typing import Iterable

from gun_os.config.settings import settings
from gun_os.io.stt.base import SpeechToText
from gun_os.utils.logging import logger


class WhisperCppSTT(SpeechToText):
    def __init__(self, binary: str | None = None, model_path: Path | None = None) -> None:
        self.binary = binary or settings.audio.whisper_binary
        self.model_path = model_path or settings.audio.whisper_model_path

    def transcribe(self, audio_stream: Iterable[bytes]) -> str:  # pragma: no cover - integration heavy
        fd, tmp_path_str = tempfile.mkstemp(suffix='.wav')
        tmp_path = Path(tmp_path_str)
        with open(fd, 'wb') as f:
            for chunk in audio_stream:
                f.write(chunk)
        cmd = [self.binary, '--model', str(self.model_path), '--file', str(tmp_path), '--language', 'en']
        logger.info('Running whisper.cpp: %s', ' '.join(cmd))
        try:
            completed = subprocess.run(cmd, capture_output=True, text=True, check=False)
        finally:
            tmp_path.unlink(missing_ok=True)
        if completed.returncode != 0:
            logger.error('whisper.cpp failed: %s', completed.stderr)
            return ''
        return completed.stdout.strip()
