import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import List


def _split_env_list(value: str | None) -> List[str]:
    if not value:
        return []
    return [item.strip() for item in value.split(',') if item.strip()]


def _path_env(name: str, default: str) -> Path:
    return Path(os.getenv(name, default)).expanduser().resolve()


@dataclass
class AudioConfig:
    wake_words: List[str] = field(default_factory=lambda: _split_env_list(os.getenv('GUN_WAKE_WORDS', 'hey,hello')))
    sample_rate: int = int(os.getenv('GUN_SAMPLE_RATE', 16000))
    device: str | None = os.getenv('GUN_AUDIO_DEVICE')
    mode: str = os.getenv('GUN_AUDIO_MODE', 'toggle')  # toggle | always_on | ptt
    silence_timeout_seconds: float = float(os.getenv('GUN_SILENCE_TIMEOUT', 1.5))
    max_utterance_seconds: float = float(os.getenv('GUN_MAX_UTTERANCE', 15.0))
    confirmation_ttl_seconds: int = int(os.getenv('GUN_CONFIRM_TTL_SECONDS', 20))
    confirmation_beep_path: Path | None = None if not os.getenv('GUN_BEEP_PATH') else _path_env('GUN_BEEP_PATH', '')
    porcupine_binary: str = os.getenv('GUN_PORCUPINE_BIN', 'porcupine_demo_mic')
    porcupine_keywords: List[str] = field(default_factory=lambda: _split_env_list(os.getenv('GUN_PORCUPINE_KEYWORDS', 'porcupine')))
    whisper_binary: str = os.getenv('GUN_WHISPER_BIN', 'whisper.cpp')
    whisper_model_path: Path = field(default_factory=lambda: _path_env('GUN_WHISPER_MODEL', '~/models/ggml-base.en.bin'))
    piper_binary: str = os.getenv('GUN_PIPER_BIN', 'piper')
    piper_model_path: Path = field(default_factory=lambda: _path_env('GUN_PIPER_MODEL', '~/models/en_US-amy-low.onnx'))


@dataclass
class MemoryConfig:
    data_dir: Path = field(default_factory=lambda: _path_env('GUN_DATA_DIR', './data'))
    vector_db_path: Path = field(init=False)
    conversation_log_path: Path = field(init=False)
    max_conversation_turns: int = int(os.getenv('GUN_MAX_CONVERSATION_TURNS', 20))
    onboarding_asked_flag: Path = field(init=False)
    profile_path: Path = field(init=False)

    def __post_init__(self) -> None:
        self.vector_db_path = self.data_dir / 'vector_store'
        self.conversation_log_path = self.data_dir / 'logs' / 'transcripts.log'
        self.onboarding_asked_flag = self.data_dir / 'state' / 'onboarding.done'
        self.profile_path = self.data_dir / 'state' / 'profile.json'


@dataclass
class SystemConfig:
    allowed_commands: List[str] = field(default_factory=lambda: _split_env_list(os.getenv('GUN_ALLOWED_COMMANDS', 'ls,pwd,cat,echo,df,docker,ps')))
    dangerous_commands: List[str] = field(default_factory=lambda: _split_env_list(os.getenv('GUN_DANGEROUS_COMMANDS', 'rm,shutdown,reboot,halt,dd,systemctl')))
    allowed_read_dirs: List[Path] = field(default_factory=lambda: [_path_env('GUN_ALLOWED_READ_DIRS', '/data'), _path_env('GUN_ALLOWED_READ_DIRS_EXTRA', './projects/agent')])
    sandbox_write_dir: Path = field(default_factory=lambda: _path_env('GUN_SANDBOX_WRITE_DIR', './data/outputs'))
    confirmation_cache_ttl_minutes: int = int(os.getenv('GUN_CONFIRM_TTL_MINUTES', 60))


@dataclass
class WebConfig:
    user_agent: str = os.getenv('GUN_WEB_USER_AGENT', 'gun-os/0.1')
    timeout_seconds: int = int(os.getenv('GUN_WEB_TIMEOUT', 10))


@dataclass
class LoggingConfig:
    level: str = os.getenv('GUN_LOG_LEVEL', 'INFO')
    audit_log_path: Path = field(default_factory=lambda: _path_env('GUN_AUDIT_LOG_PATH', './data/logs/audit.log'))
    retention_days: int | None = int(os.getenv('GUN_LOG_RETENTION_DAYS', '0')) or None  # 0 means keep all


@dataclass
class AppConfig:
    env: str = os.getenv('GUN_ENV', 'development')
    audio: AudioConfig = field(default_factory=AudioConfig)
    memory: MemoryConfig = field(default_factory=MemoryConfig)
    system: SystemConfig = field(default_factory=SystemConfig)
    web: WebConfig = field(default_factory=WebConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    user_name: str = os.getenv('GUN_USER_NAME', 'dhairya')
    api_token: str | None = os.getenv('GUN_API_TOKEN')


settings = AppConfig()
