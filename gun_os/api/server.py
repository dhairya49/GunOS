from fastapi import FastAPI, HTTPException, Header, Depends
from pydantic import BaseModel

from gun_os.agent.loop import AgentLoop
from gun_os.agent.onboarding import OnboardingManager
from gun_os.agent.executor import Executor
from gun_os.tools.system.shell import SafeShellTool
from gun_os.tools.web.client import WebFetchTool
from gun_os.utils.logging import configure_logging
from gun_os.config.settings import settings
from gun_os.io.voice.manager import voice_manager


class _EchoTool:
    name = 'echo'
    description = 'Return text'

    def validate(self, **kwargs):
        return

    def run(self, **kwargs):
        return {'ok': True, 'result': kwargs.get('text', '')}


configure_logging()


def _build_agent() -> AgentLoop:
    tools = {
        'safe_shell': SafeShellTool(),
        'web_fetch': WebFetchTool(),
        'echo': _EchoTool(),
    }
    executor = Executor(tools)
    return AgentLoop(executor)


agent = _build_agent()
onboarding = OnboardingManager()
app = FastAPI(title='GUN OS API', version='0.1')


class CommandRequest(BaseModel):
    text: str
    confirmation: bool | None = False


def require_token(authorization: str | None = Header(None), x_api_key: str | None = Header(None)) -> None:
    token = settings.api_token
    provided = None
    if authorization and authorization.lower().startswith('bearer '):
        provided = authorization.split(' ', 1)[1]
    if x_api_key:
        provided = x_api_key
    if not token:
        raise HTTPException(status_code=503, detail='API token not configured')
    if provided != token:
        raise HTTPException(status_code=401, detail='Invalid token')


@app.get('/health')
def health() -> dict:
    return {'status': 'ok'}


@app.get('/status')
def status() -> dict:
    return {
        'env': settings.env,
        'user': settings.user_name,
        'onboarding_needed': onboarding.needs_onboarding(),
        'data_dir': str(settings.memory.data_dir),
        'log_level': settings.logging.level,
    }


@app.get('/onboarding')
def onboarding_status() -> dict:
    return {
        'needs_onboarding': onboarding.needs_onboarding(),
        'questions': onboarding.get_questions() if onboarding.needs_onboarding() else [],
        'profile_path': str(onboarding.profile_path),
    }


@app.post('/agent/command')
def agent_command(req: CommandRequest) -> dict:
    if onboarding.needs_onboarding():
        raise HTTPException(status_code=412, detail='Onboarding required first')
    result = agent.handle_text(req.text, confirmation=req.confirmation or False)
    return result


@app.get('/voice/status')
def voice_status(_: None = Depends(require_token)) -> dict:
    return voice_manager.status()


@app.post('/voice/start')
def voice_start(_: None = Depends(require_token)) -> dict:
    voice_manager.start()
    return {'ok': True, 'status': voice_manager.status()}


@app.post('/voice/stop')
def voice_stop(_: None = Depends(require_token)) -> dict:
    voice_manager.stop()
    return {'ok': True, 'status': voice_manager.status()}


class _EchoTool:
    name = 'echo'
    description = 'Return text'

    def validate(self, **kwargs):
        return

    def run(self, **kwargs):
        return {'ok': True, 'result': kwargs.get('text', '')}
