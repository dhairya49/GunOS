from gun_os.agent.loop import AgentLoop
from gun_os.agent.executor import Executor
from gun_os.tools.system.shell import SafeShellTool
from gun_os.tools.web.client import WebFetchTool


def test_agent_loop_text_mode():
    tools = {
        'safe_shell': SafeShellTool(allowed_commands=['echo']),
        'web_fetch': WebFetchTool(),
        'echo': _EchoTool(),
    }
    loop = AgentLoop(Executor(tools))
    result = loop.handle_text('hello')
    assert 'response' in result


class _EchoTool:
    name = 'echo'
    description = 'Return text'

    def validate(self, **kwargs):
        return

    def run(self, **kwargs):
        return {'ok': True, 'result': kwargs.get('text', '')}
