import queue
import time
from typing import Callable, Iterable

from gun_os.config.settings import settings
from gun_os.utils.logging import logger


AudioSource = Callable[[], Iterable[bytes]]


def sounddevice_source() -> AudioSource:
    try:
        import sounddevice as sd  # type: ignore
    except ImportError:  # pragma: no cover - optional
        logger.info('sounddevice not available; falling back to arecord source')
        return arecord_source()

    sample_rate = settings.audio.sample_rate
    silence_timeout = settings.audio.silence_timeout_seconds
    max_seconds = settings.audio.max_utterance_seconds
    blocksize = 1024
    silence_threshold = 500  # arbitrary int16 energy threshold

    def _source() -> Iterable[bytes]:
        q: queue.Queue[bytes] = queue.Queue()
        last_voice_time = time.time()

        def callback(indata, frames, time_info, status):  # type: ignore
            nonlocal last_voice_time
            if status:
                logger.debug('sounddevice status: %s', status)
            data = bytes(indata)
            q.put(data)
            # simple energy check
            import struct

            ints = struct.unpack('<' + 'h' * (len(data) // 2), data)
            energy = max(abs(x) for x in ints) if ints else 0
            now = time.time()
            if energy > silence_threshold:
                last_voice_time = now
            if (now - start_time) > max_seconds or (now - last_voice_time) > silence_timeout:
                q.put(None)  # sentinel

        start_time = time.time()
        with sd.RawInputStream(
            samplerate=sample_rate,
            blocksize=blocksize,
            device=settings.audio.device,
            dtype='int16',
            channels=1,
            callback=callback,
        ):
            while True:
                chunk = q.get()
                if chunk is None:
                    break
                yield chunk

    return _source


def arecord_source() -> AudioSource:
    import subprocess
    import tempfile
    from pathlib import Path

    sample_rate = settings.audio.sample_rate
    max_seconds = int(settings.audio.max_utterance_seconds)

    def _source() -> Iterable[bytes]:
        fd, path_str = tempfile.mkstemp(suffix='.wav')
        path = Path(path_str)
        cmd = [
            'arecord',
            '-d', str(max_seconds),
            '-f', 'S16_LE',
            '-r', str(sample_rate),
            '-c', '1',
            str(path),
        ]
        try:
            proc = subprocess.run(cmd, capture_output=True, check=False)
            if proc.returncode != 0:
                logger.error('arecord failed: %s', proc.stderr)
                return
            data = path.read_bytes()
            yield data
        finally:
            path.unlink(missing_ok=True)

    return _source


def default_audio_source() -> AudioSource:
    return sounddevice_source()
