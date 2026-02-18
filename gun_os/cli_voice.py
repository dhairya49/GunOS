"""CLI runner for voice loop.

Requires binaries:
- Porcupine demo binary in PATH (or GUN_PORCUPINE_BIN)
- whisper.cpp in PATH (or GUN_WHISPER_BIN) with model
- piper in PATH (or GUN_PIPER_BIN) with model
Optional: sounddevice for live capture; falls back to arecord.
"""
import signal
import sys

from gun_os.api.server import _build_agent  # reuse builder without touching agent loop
from gun_os.io.stt.whisper_cpp import WhisperCppSTT
from gun_os.io.tts.piper import PiperTTS
from gun_os.io.voice.capture import default_audio_source
from gun_os.io.voice.loop import VoiceLoop
from gun_os.io.wake.porcupine_adapter import PorcupineWakeWordDetector
from gun_os.utils.logging import configure_logging, logger


def main() -> None:  # pragma: no cover
    configure_logging()
    agent = _build_agent()

    stt = WhisperCppSTT()
    tts = PiperTTS()
    wake = PorcupineWakeWordDetector(on_detect=lambda: None)

    loop = VoiceLoop(
        wake_detector=wake,
        stt=stt,
        tts=tts,
        agent_handler=lambda text, **kwargs: agent.handle_text(text, **kwargs),
        audio_source=default_audio_source(),
    )

    def handle_sigint(sig, frame):  # noqa: ARG001
        logger.info('Stopping voice loop...')
        loop.stop()
        sys.exit(0)

    signal.signal(signal.SIGINT, handle_sigint)
    logger.info('Starting voice loop; say wake word to begin')
    loop.start()
    signal.pause()


if __name__ == '__main__':
    main()
