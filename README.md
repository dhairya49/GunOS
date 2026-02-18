# GUN OS

Voice-first, agentic AI operating layer targeting Raspberry Pi / ARM. Modular, configurable, and production-lean.

## Features
- Voice-first ready: wake-word abstraction, STT/TTS interfaces; always-on/push-to-talk toggle.
- Agent loop: Perceive → Plan → Act → Evaluate → Respond.
- Tooling: plugin-ready tools with safe shell execution and web-fetch stub.
- Memory: short-term conversation buffer; vector memory interface with pluggable embedder/store; onboarding questions captured to profile.
- Safety: command allow/deny lists, confirmation cache, audit logging of tool usage.
- Config: environment-driven settings, no hardcoded secrets.
- Deployment: Dockerfile for Python 3.11 slim; ARM-friendly dependencies.

## Structure
```
gun_os/
  agent/           # intent parsing, planning, execution, reflection, loop
  config/          # env-driven settings
  io/              # wake word, stt, tts abstractions
  memory/          # vector memory + conversation buffer
  tools/           # base Tool + system/web tools
  utils/           # logging, registry helpers
  plugins/         # extension point for user-provided modules
main.py            # text-mode runner wiring agent + tools
requirements.txt
Dockerfile
README.md
```

## Key Components
- `AgentLoop`: orchestrates parse → plan → execute → reflect; stores convo + vector events.
- `IntentParser`: rule-based stub; replace with LLM/ASR output.
- `Planner`: maps intents to tool steps; extend for multi-step reasoning.
- `Executor`: runs tools with validation + error capture.
- `SafeShellTool`: guarded command runner with allowlist/denylist + timeout.
- `WebFetchTool`: stub for live web access; implement HTTP client + parser.
- `VectorMemory`: interface-driven; current in-memory placeholder with pluggable embedder/store.
- `ConversationBuffer`: bounded short-term memory.
- `WakeWordDetector`, `SpeechToText`, `TextToSpeech`: abstract interfaces for Pi-friendly audio stacks.

## Config
Environment variables (defaults in `config/settings.py`):
- `GUN_WAKE_WORDS` (default `hey,hello`), `GUN_AUDIO_MODE` (`toggle|always_on|ptt`), `GUN_SAMPLE_RATE`
- `GUN_ALLOWED_COMMANDS` (default `ls,pwd,cat,echo,df,docker,ps`), `GUN_DANGEROUS_COMMANDS`
- `GUN_ALLOWED_READ_DIRS`, `GUN_ALLOWED_READ_DIRS_EXTRA`, `GUN_SANDBOX_WRITE_DIR`
- `GUN_VECTOR_DB_PATH`, `GUN_MAX_CONVERSATION_TURNS`
- `GUN_LOG_LEVEL`, `GUN_AUDIT_LOG_PATH`, `GUN_LOG_RETENTION_DAYS`
- `GUN_ENV`, `GUN_WEB_TIMEOUT`, `GUN_WEB_USER_AGENT`, `GUN_USER_NAME`
- `GUN_API_TOKEN` (required for voice control endpoints)

## Running (dev)
```
pip install -r requirements.txt
# Text loop
python -m gun_os.main
# API server
uvicorn gun_os.api.server:app --reload
```

## Voice (adapters)
- Wake word: Porcupine demo binary (`GUN_PORCUPINE_BIN`, keywords via `GUN_PORCUPINE_KEYWORDS`)
- STT: whisper.cpp binary (`GUN_WHISPER_BIN`, model `GUN_WHISPER_MODEL`)
- TTS: piper binary (`GUN_PIPER_BIN`, model `GUN_PIPER_MODEL`)
- Beep: auto-generated tone; override via `GUN_BEEP_PATH`
- Timeouts: `GUN_SILENCE_TIMEOUT` (1.5s default), `GUN_MAX_UTTERANCE` (15s)

Adapters run via subprocess; ensure binaries/models exist and are in `PATH` or configured via env.

## Voice CLI runner
```
python -m gun_os.cli_voice
```
Requires porcupine demo binary, whisper.cpp, piper available; uses `sounddevice` if installed, otherwise `arecord`.

## API voice control
- `GET /voice/status` (auth required)
- `POST /voice/start` (auth required)
- `POST /voice/stop` (auth required)
Pass token via `Authorization: Bearer <token>` or `X-API-Key`; set `GUN_API_TOKEN`.

## Docker
```
docker build -t gun-os .
docker run --rm -it gun-os
```

## Extending
- Tools: subclass `Tool` and register in `gun_os/main.py` or a plugin loader.
- Memory: implement `VectorStore` and `EmbeddingProvider`, pass into `VectorMemory`.
- Audio: provide concrete classes for `WakeWordDetector`, `SpeechToText`, `TextToSpeech` and wire into a voice loop runner.
- Planner/Intent: swap with LLM-based components; keep interfaces stable.

## Production Notes
- Replace placeholder embeddings with local model (`llama.cpp`, `sentence-transformers`, etc.).
- Implement wake-word + streaming STT/TTS suited to Raspberry Pi (e.g., Porcupine + whisper.cpp + piper).
- Expose gRPC/HTTP API via FastAPI/uvicorn if needed; run as systemd service on Pi.
- Harden command allowlists per device; add audit log persistence.
- Add tests under `tests/` and type-checking (`mypy`) for reliability.

