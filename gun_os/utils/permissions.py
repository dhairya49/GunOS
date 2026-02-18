import time
from dataclasses import dataclass
from typing import Dict, Optional

from gun_os.config.settings import settings


class ActionCategory:
    SHELL_SAFE = 'shell_safe'
    SHELL_DESTRUCTIVE = 'shell_destructive'
    SHELL_UPDATE = 'shell_update'
    DOWNLOAD = 'download'
    SCRAPE = 'scrape'
    CLOSE_APP = 'close_app'
    OPEN_NON_ALLOWLISTED_APP = 'open_non_allowlisted_app'
    GPIO_WRITE = 'gpio_write'
    DELETE = 'delete'


@dataclass
class Decision:
    allowed: bool
    reason: str = ''


class ConfirmationCache:
    def __init__(self, ttl_seconds: int) -> None:
        self.ttl_seconds = ttl_seconds
        self.cache: Dict[str, float] = {}

    def set(self, key: str) -> None:
        self.cache[key] = time.time()

    def is_valid(self, key: str) -> bool:
        ts = self.cache.get(key)
        if ts is None:
            return False
        return (time.time() - ts) < self.ttl_seconds


class PermissionManager:
    def __init__(self) -> None:
        self.cache = ConfirmationCache(settings.audio.confirmation_ttl_seconds)

    def require_confirmation(self, category: str, resource: str = '') -> bool:
        key = f'{category}:{resource}' if resource else category
        if category == ActionCategory.DELETE:
            return True
        if category in {ActionCategory.SHELL_UPDATE, ActionCategory.DOWNLOAD, ActionCategory.SCRAPE, ActionCategory.GPIO_WRITE, ActionCategory.CLOSE_APP, ActionCategory.OPEN_NON_ALLOWLISTED_APP}:
            return not self.cache.is_valid(key)
        return False

    def confirm(self, category: str, resource: str = '') -> None:
        key = f'{category}:{resource}' if resource else category
        self.cache.set(key)

    def command_allowed(self, command: str) -> Decision:
        if command in settings.system.dangerous_commands:
            return Decision(False, 'command blocked')
        if command not in settings.system.allowed_commands:
            return Decision(False, 'command not allowlisted')
        return Decision(True)

    def path_read_allowed(self, path: str) -> Decision:
        # simple prefix check against allowed dirs
        from pathlib import Path

        p = Path(path).resolve()
        for allowed in settings.system.allowed_read_dirs:
            try:
                if p.is_relative_to(allowed):  # py3.9+ in pathlib
                    return Decision(True)
            except Exception:
                # Fallback for py3.10; implement manually
                if str(p).startswith(str(allowed.resolve())):
                    return Decision(True)
        return Decision(False, 'read path not allowlisted')

    def path_write_allowed(self, path: str) -> Decision:
        from pathlib import Path

        p = Path(path).resolve()
        sandbox = settings.system.sandbox_write_dir.resolve()
        try:
            if p.is_relative_to(sandbox):
                return Decision(True)
        except Exception:
            if str(p).startswith(str(sandbox)):
                return Decision(True)
        return Decision(False, 'write path outside sandbox')


def get_permission_manager() -> PermissionManager:
    return PermissionManager()
