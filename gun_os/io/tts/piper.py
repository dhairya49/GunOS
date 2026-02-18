import subprocess
from pathlib import Path

from gun_os.config.settings import settings
from gun_os.io.tts.base import TextToSpeech
from gun_os.utils.logging import logger


class PiperTTS(TextToSpeech):
    def __init__(self, binary: str | None = None, model_path: Path | None = None) -> None:
        self.binary = binary or settings.audio.piper_binary
        self.model_path = model_path or settings.audio.piper_model_path

    def synthesize(self, text: str) -> bytes:  # pragma: no cover - integration heavy
        cmd = [self.binary, '--model', str(self.model_path), '--output_file', '-']
        logger.info('Running piper TTS')
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stdout, stderr = proc.communicate(input=text.encode('utf-8'))
        if proc.returncode != 0:
            logger.error('piper failed: %s', stderr.decode('utf-8', errors='ignore'))
            return b''
        return stdout
