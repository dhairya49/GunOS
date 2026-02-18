from typing import Any, Dict

from gun_os.tools.base import Tool


class WebFetchTool(Tool):
    name = 'web_fetch'
    description = 'Stub for web fetching; to be implemented with HTTP client and parser.'

    def validate(self, **kwargs: Any) -> None:  # pragma: no cover - simple stub
        return

    def run(self, **kwargs: Any) -> Dict[str, Any]:  # pragma: no cover - simple stub
        return {'ok': False, 'error': 'web fetch not implemented'}
