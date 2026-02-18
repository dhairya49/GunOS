from typing import Any, Dict, List

from gun_os.agent.intent import Intent


class Plan:
    def __init__(self, steps: List[Dict[str, Any]]) -> None:
        self.steps = steps


class Planner:
    def create_plan(self, intent: Intent) -> Plan:
        steps: List[Dict[str, Any]] = []
        if intent.name == 'run_command':
            steps.append({'tool': 'safe_shell', 'args': {'command': intent.slots['command']}})
        elif intent.name == 'web_search':
            steps.append({'tool': 'web_fetch', 'args': {'query': intent.slots['query']}})
        else:
            steps.append({'tool': 'echo', 'args': {'text': intent.slots.get('text', '')}})
        return Plan(steps)
