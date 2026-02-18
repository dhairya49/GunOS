"""Entrypoint wiring core components. For production, wrap with API or voice loop."""

from gun_os.agent.executor import Executor
from gun_os.agent.loop import AgentLoop
from gun_os.agent.onboarding import OnboardingManager
from gun_os.tools.system.shell import SafeShellTool
from gun_os.tools.web.client import WebFetchTool
from gun_os.utils.logging import configure_logging, logger


def build_agent() -> AgentLoop:
    tools = {
        'safe_shell': SafeShellTool(),
        'web_fetch': WebFetchTool(),
        'echo': _EchoTool(),
    }
    executor = Executor(tools)
    return AgentLoop(executor)


class _EchoTool:
    name = 'echo'
    description = 'Return text'

    def validate(self, **kwargs):  # pragma: no cover - trivial
        return

    def run(self, **kwargs):  # pragma: no cover - trivial
        return {'ok': True, 'result': kwargs.get('text', '')}


def main() -> None:  # pragma: no cover - entrypoint
    configure_logging()
    _maybe_run_onboarding()
    agent = build_agent()
    logger.info('GUN OS agent started (text mode). Type ctrl+c to exit.')
    try:
        while True:
            text = input('You: ')
            result = agent.handle_text(text)
            print('GUN:', result['response'])
    except KeyboardInterrupt:
        logger.info('Shutting down...')


def _maybe_run_onboarding() -> None:
    ob = OnboardingManager()
    if not ob.needs_onboarding():
        return
    logger.info('Starting first-boot onboarding for %s', ob.profile_path)
    answers = {}
    for q in ob.get_questions():
        ans = input(f'{q} ')
        answers[q] = ans
    ob.record_answers(answers)


if __name__ == '__main__':
    main()
