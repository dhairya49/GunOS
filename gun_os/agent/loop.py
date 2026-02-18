from pathlib import Path
from typing import Any, Dict

from gun_os.agent.executor import Executor
from gun_os.agent.intent import IntentParser
from gun_os.agent.planner import Planner
from gun_os.agent.reflection import Reflection
from gun_os.memory.conversation import ConversationBuffer
from gun_os.memory.vector_memory import VectorMemory
from gun_os.utils.logging import audit_logger, logger
from gun_os.config.settings import settings


class AgentLoop:
    def __init__(self, executor: Executor, memory: VectorMemory | None = None) -> None:
        self.intent_parser = IntentParser()
        self.planner = Planner()
        self.executor = executor
        self.reflection = Reflection()
        self.memory = memory or VectorMemory()
        self.conversation = ConversationBuffer()
        self._transcript_path = settings.memory.conversation_log_path
        self._ensure_log_dir()

    def _ensure_log_dir(self) -> None:
        self._transcript_path.parent.mkdir(parents=True, exist_ok=True)

    def handle_text(self, text: str, *, confirmation: bool = False) -> Dict[str, Any]:
        logger.info('Handling input: %s', text)
        self._log_turn('user', text)
        self.conversation.add_turn('user', text)
        intent = self.intent_parser.parse(text)
        plan = self.planner.create_plan(intent)
        execution = self.executor.execute(plan.steps, confirmation=confirmation)
        self.memory.add_event(text, metadata={'intent': intent.name})
        reflection = self.reflection.evaluate({'results': execution.results})
        response = self._format_response(execution.results)
        self.conversation.add_turn('assistant', response)
        self._log_turn('assistant', response)
        audit_logger.info('TRACE intent=%s plan=%s results=%s reflection=%s', intent.name, plan.steps, execution.results, reflection)
        return {'response': response, 'trace': execution.results, 'reflection': reflection}

    def _log_turn(self, speaker: str, content: str) -> None:
        with self._transcript_path.open('a', encoding='utf-8') as f:
            f.write(f'{speaker}: {content}\n')

    def _format_response(self, results: list[Dict[str, Any]]) -> str:
        if not results:
            return 'No action taken.'
        fragments = []
        for result in results:
            if result.get('ok'):
                fragments.append(result.get('stdout') or result.get('result') or 'ok')
            else:
                fragments.append(f"error: {result.get('error')}")
        return '\n'.join(fragments)
