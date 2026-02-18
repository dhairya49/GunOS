import types
import time

import pytest
from fastapi.testclient import TestClient

from gun_os.api.server import app, settings
from gun_os.utils.permissions import ConfirmationCache, PermissionManager
from gun_os.io.voice.loop import VoiceLoop, _is_cancel, _is_confirm
from gun_os.io.wake.detector import WakeWordDetector
from gun_os.io.stt.base import SpeechToText
from gun_os.io.tts.base import TextToSpeech
from gun_os.io.voice.capture import default_audio_source
from gun_os.utils.audio import BeepPlayer
from gun_os.io.voice import loop as voice_loop_module
from gun_os.io.voice.manager import voice_manager


class DummyWake(WakeWordDetector):
    def __init__(self):
        super().__init__('dummy', lambda: None)

    def start(self):
        return

    def stop(self):
        return


class DummySTT(SpeechToText):
    def __init__(self, output: str = ''):
        self.output = output

    def transcribe(self, audio_stream):
        return self.output


class DummyTTS(TextToSpeech):
    def synthesize(self, text: str) -> bytes:
        return b''


@pytest.fixture(autouse=True)
def no_playback(monkeypatch):
    monkeypatch.setattr(voice_loop_module, '_playback', lambda *args, **kwargs: None)
    monkeypatch.setattr(BeepPlayer, 'play', lambda *args, **kwargs: None)


def test_confirmation_cache_expires(monkeypatch):
    cache = ConfirmationCache(ttl_seconds=2)
    current = 0
    monkeypatch.setattr(time, 'time', lambda: current)
    cache.set('k')
    assert cache.is_valid('k')
    current = 3
    assert not cache.is_valid('k')


def test_pending_cancel_clears(monkeypatch):
    loop = VoiceLoop(DummyWake(), DummySTT(), DummyTTS(), agent_handler=_needs_confirmation_handler, audio_source=lambda: iter(()))
    loop._process_primary_command('run dangerous')  # sets pending
    assert loop._pending_text is not None
    loop._handle_confirmation_reply('cancel')
    assert loop._pending_text is None


def test_confirmation_succeeds_clears_pending(monkeypatch):
    loop = VoiceLoop(DummyWake(), DummySTT(), DummyTTS(), agent_handler=_needs_confirmation_handler, audio_source=lambda: iter(()))
    loop._process_primary_command('run safe')
    assert loop._pending_text is not None
    loop._handle_confirmation_reply('do it')
    assert loop._pending_text is None


def test_pending_expires_on_wake(monkeypatch):
    loop = VoiceLoop(DummyWake(), DummySTT(output=''), DummyTTS(), agent_handler=_needs_confirmation_handler, audio_source=lambda: iter(()))
    loop._pending_text = 'old'
    loop._pending_deadline = time.time() - 1
    loop._on_wake()
    assert loop._pending_text is None


def _needs_confirmation_handler(text, confirmation=False):
    if not confirmation:
        return {'response': 'needs confirmation', 'trace': [{'error': 'confirmation required'}]}
    return {'response': 'confirmed', 'trace': [{'ok': True}]}


def test_permission_manager_blocks_forbidden():
    pm = PermissionManager()
    decision = pm.command_allowed('rm')
    assert not decision.allowed


def test_voice_manager_idempotent(monkeypatch):
    starts = {'count': 0}
    stops = {'count': 0}

    class FakeLoop:
        def __init__(self, *args, **kwargs):
            pass

        def start(self):
            starts['count'] += 1

        def stop(self):
            stops['count'] += 1

    monkeypatch.setattr('gun_os.io.voice.manager.VoiceLoop', FakeLoop)
    voice_manager.stop()  # ensure clean
    voice_manager.start()
    voice_manager.start()
    assert starts['count'] == 1
    voice_manager.stop()
    voice_manager.stop()
    assert stops['count'] == 1


def test_api_token_missing(monkeypatch):
    client = TestClient(app)
    settings.api_token = None
    resp = client.post('/voice/start')
    assert resp.status_code == 503


def test_api_token_present_but_not_provided(monkeypatch):
    client = TestClient(app)
    settings.api_token = 'secret'
    resp = client.post('/voice/start')
    assert resp.status_code == 401
