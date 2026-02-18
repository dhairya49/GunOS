import logging
import sys
from pathlib import Path

from gun_os.config.settings import settings


def _ensure_dir(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def configure_logging() -> None:
    level = getattr(logging, settings.logging.level.upper(), logging.INFO)
    _ensure_dir(settings.memory.conversation_log_path)
    _ensure_dir(settings.logging.audit_log_path)

    logging.basicConfig(
        level=level,
        format='%(asctime)s | %(levelname)s | %(name)s | %(message)s',
        handlers=[logging.StreamHandler(sys.stdout)],
    )

    audit_handler = logging.FileHandler(settings.logging.audit_log_path)
    audit_handler.setLevel(logging.INFO)
    audit_handler.setFormatter(logging.Formatter('%(asctime)s | %(name)s | %(message)s'))
    logging.getLogger('gun-os.audit').addHandler(audit_handler)


logger = logging.getLogger('gun-os')
audit_logger = logging.getLogger('gun-os.audit')
