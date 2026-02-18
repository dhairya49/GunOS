import queue
import threading
import time
from typing import Callable, Iterable, Optional

from gun_os.config.settings import settings
from gun_os.io.stt.base import SpeechToText
from gun_os.io.tts.base import TextToSpeech
from gun_os.io.wake.detector import WakeWordDetector
from gun_os.utils.audio import BeepPlayer
from gun_os.utils.logging import logger


class VoiceLoop:
    """Voice pipeline: wake -> beep -> record -> STT -> agent -> TTS.

    Audio capture is left to a provided `audio_source` callable that returns an iterator of raw audio bytes.
    This keeps capture backend pluggable (e.g., sounddevice, arecord)."""

    def __init__(
        self,
        wake_detector: WakeWordDetector,
        stt: SpeechToText,
        tts: TextToSpeech,
        agent_handler: Callable[[str], dict],
        audio_source: Callable[[], Iterable[bytes]],
    ) -> None:
        self.wake_detector = wake_detector
        self.stt = stt
        self.tts = tts
        self.agent_handler = agent_handler
        self.audio_source = audio_source
        self.beep = BeepPlayer()
        self._running = False
        self._thread: threading.Thread | None = None
        self._pending_text: Optional[str] = None
        self._pending_deadline: float = 0.0

    def start(self) -> None:  # pragma: no cover - integration heavy
        if self._running:
            return
        self._running = True
        self.wake_detector.on_detect = self._on_wake  # type: ignore
        self.wake_detector.start()

    def stop(self) -> None:  # pragma: no cover
        self._running = False
        self.wake_detector.stop()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1)

    def _on_wake(self) -> None:
        # expire pending confirmation before any IO
        if self._pending_text and time.time() > self._pending_deadline:
            logger.info('Pending confirmation expired')
            self._pending_text = None
            self._pending_deadline = 0.0
        if not self._running:
            return
        self.beep.play()
        logger.info('Listening for utterance')
        audio_iter = self.audio_source()
        transcript = self.stt.transcribe(_bounded(audio_iter, settings.audio.max_utterance_seconds, settings.audio.silence_timeout_seconds))
        if not transcript:
            logger.info('No transcript captured')
            return
        if self._pending_text:
            self._handle_confirmation_reply(transcript)
            return
        self._process_primary_command(transcript)

    def _process_primary_command(self, transcript: str) -> None:
        result = self.agent_handler(transcript)
        if _needs_confirmation(result):
            self._pending_text = transcript
            self._pending_deadline = time.time() + settings.audio.confirmation_ttl_seconds
            prompt = 'I need your confirmation to run that. Say do it to proceed or say cancel to abort.'
            _playback(self.tts.synthesize(prompt))
            return
        response_text = result.get('response', '') if isinstance(result, dict) else str(result)
        _playback(self.tts.synthesize(response_text))

    def _handle_confirmation_reply(self, transcript: str) -> None:
        if _is_cancel(transcript):
            self._pending_text = None
            _playback(self.tts.synthesize('Cancelled'))
            return
        if _is_confirm(transcript):
            original = self._pending_text
            self._pending_text = None
            result = self.agent_handler(original, confirmation=True)
            response_text = result.get('response', '') if isinstance(result, dict) else str(result)
            _playback(self.tts.synthesize(response_text))
            return
        # unrecognized response, ask again within TTL
        _playback(self.tts.synthesize('Please say do it to confirm or cancel to abort.'))


def _bounded(audio_iter: Iterable[bytes], max_seconds: float, silence_timeout: float) -> Iterable[bytes]:
    # Placeholder: relies on upstream audio_source to stop on silence; here we just forward.
    start = time.time()
    for chunk in audio_iter:
        if (time.time() - start) > max_seconds:
            break
        yield chunk


def _playback(audio_bytes: bytes) -> None:
    if not audio_bytes:
        return
    # Simple playback via system player
    from gun_os.utils.audio import BeepPlayer
    import tempfile
    from pathlib import Path
    import subprocess
    import shutil

    fd, path_str = tempfile.mkstemp(suffix='.wav')
    path = Path(path_str)
    with open(fd, 'wb') as f:
        f.write(audio_bytes)
    player = None
    for candidate in ['afplay', 'paplay', 'aplay', 'play']:
        if shutil.which(candidate):
            player = candidate
            break
    if player:
        subprocess.run([player, str(path)], check=False)
    path.unlink(missing_ok=True)


def _needs_confirmation(result: dict) -> bool:
    trace = result.get('trace') if isinstance(result, dict) else None
    if not trace:
        return False
    for step in trace:
        error = str(step.get('error', '')).lower()
        if 'confirmation required' in error:
            return True
    return False


def _is_confirm(text: str) -> bool:
    lowered = text.lower().strip()
    return lowered in {'yes', 'yeah', 'do it', 'start', 'okay', 'ok'}


def _is_cancel(text: str) -> bool:
    lowered = text.lower().strip()
    return lowered in {'cancel', 'stop', 'never mind', 'abort'}
