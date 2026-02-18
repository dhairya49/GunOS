from typing import Any, Dict, List

from gun_os.tools.base import Tool
from gun_os.utils.logging import logger


class ExecutionResult:
    def __init__(self, results: List[Dict[str, Any]]) -> None:
        self.results = results


class Executor:
    def __init__(self, tools: dict[str, Tool]) -> None:
        self.tools = tools

    def execute(self, steps: List[Dict[str, Any]], confirmation: bool = False) -> ExecutionResult:
        outcomes: List[Dict[str, Any]] = []
        for step in steps:
            tool_name = step['tool']
            args = step.get('args', {}).copy()
            # Pass confirmation flag if tool can use it and caller provided.
            if 'confirmation' not in args:
                args['confirmation'] = confirmation
            tool = self.tools.get(tool_name)
            if not tool:
                logger.error('Tool %s not found', tool_name)
                outcomes.append({'ok': False, 'error': f'Tool {tool_name} not found'})
                continue
            try:
                tool.validate(**args)
                result = tool.run(**args)
                outcomes.append(result)
            except Exception as exc:  # pylint: disable=broad-except
                logger.exception('Tool %s failed', tool_name)
                outcomes.append({'ok': False, 'error': str(exc)})
        return ExecutionResult(outcomes)
