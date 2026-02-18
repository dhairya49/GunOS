import threading
from typing import Optional

from gun_os.config.settings import settings
from gun_os.io.stt.whisper_cpp import WhisperCppSTT
from gun_os.io.tts.piper import PiperTTS
from gun_os.io.voice.capture import default_audio_source
from gun_os.io.voice.loop import VoiceLoop
from gun_os.io.wake.porcupine_adapter import PorcupineWakeWordDetector
from gun_os.main import build_agent
from gun_os.utils.logging import logger


class VoiceManager:
    def __init__(self) -> None:
        self._loop: Optional[VoiceLoop] = None
        self._lock = threading.Lock()
        self._running = False

    def start(self) -> None:
        with self._lock:
            if self._running:
                return
            agent = build_agent()
            wake = PorcupineWakeWordDetector(on_detect=lambda: None)
            stt = WhisperCppSTT()
            tts = PiperTTS()
            self._loop = VoiceLoop(
                wake_detector=wake,
                stt=stt,
                tts=tts,
                agent_handler=lambda text, **kwargs: agent.handle_text(text, **kwargs),
                audio_source=default_audio_source(),
            )
            self._loop.start()
            self._running = True
            logger.info('Voice loop started')

    def stop(self) -> None:
        with self._lock:
            if not self._running or not self._loop:
                return
            self._loop.stop()
            self._running = False
            logger.info('Voice loop stopped')

    def status(self) -> dict:
        return {'running': self._running}


voice_manager = VoiceManager()
