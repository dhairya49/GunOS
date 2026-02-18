import shlex
import subprocess
from typing import Any, Dict, List

from gun_os.config.settings import settings
from gun_os.tools.base import Tool
from gun_os.utils.logging import audit_logger, logger
from gun_os.utils.permissions import ActionCategory, PermissionManager


class SafeShellTool(Tool):
    name = 'safe_shell'
    description = 'Execute allowed shell commands with safety checks and logging.'

    def __init__(self, allowed_commands: List[str] | None = None, permission_manager: PermissionManager | None = None) -> None:
        self.allowed_commands = allowed_commands or settings.system.allowed_commands
        self.blocked_commands = settings.system.dangerous_commands
        self.perms = permission_manager or PermissionManager()

    def validate(self, *, command: str, args: List[str] | None = None, confirmation: bool = False) -> None:
        parts = [command] + (args or [])
        if command in self.blocked_commands:
            raise PermissionError(f'Command {command} is blocked')
        if command not in self.allowed_commands:
            raise PermissionError(f'Command {command} not in allowlist')
        for part in parts:
            if any(bad in part for bad in [';', '&&', '||', '|', '>']):
                raise PermissionError('Command chaining and redirection are not allowed')
        # classify as update if command is package manager
        category = ActionCategory.SHELL_UPDATE if command in {'apt', 'brew', 'pip', 'pip3'} else ActionCategory.SHELL_SAFE
        if category != ActionCategory.SHELL_SAFE:
            if self.perms.require_confirmation(category, command) and not confirmation:
                raise PermissionError('Confirmation required for this command')

    def run(self, *, command: str, args: List[str] | None = None, timeout: int = 10, confirmation: bool = False) -> Dict[str, Any]:
        self.validate(command=command, args=args, confirmation=confirmation)
        cmd_list = [command] + (args or [])
        logger.info('Executing safe command: %s', ' '.join(cmd_list))
        audit_logger.info('TOOL safe_shell %s', ' '.join(cmd_list))
        try:
            completed = subprocess.run(
                cmd_list,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            logger.error('Command timed out: %s', exc)
            return {'ok': False, 'error': 'timeout'}

        return {
            'ok': completed.returncode == 0,
            'returncode': completed.returncode,
            'stdout': completed.stdout,
            'stderr': completed.stderr,
        }
