import asyncio
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.agents.router import AgentRouter
from app.agents.general_agent import GeneralAgent
from app.agents.threat_intel_agent import ThreatIntelAgent
from app.agents.cybersecurity_agent import CybersecurityAgent
from app.nlp.intent_types import IntentType


class DummyLLM:
    async def generate(self, prompt, **kwargs):
        return "ok"

    async def stream(self, prompt, **kwargs):
        yield "ok"

    def provider_name(self):
        return "test"

    def model_name(self):
        return "test"

    async def health(self):
        return {"status": "online"}


class TestAgentRouter(unittest.TestCase):

    def test_router_routes_known_intents_to_specialized_agents(self):
        router = AgentRouter(DummyLLM())

        self.assertIsInstance(router.get_agent(IntentType.GREETING), GeneralAgent)
        self.assertIsInstance(router.get_agent(IntentType.THREAT_INTELLIGENCE), ThreatIntelAgent)
        self.assertIsInstance(router.get_agent(IntentType.CYBERSECURITY_ANALYSIS), CybersecurityAgent)

    def test_general_agent_accepts_memory_context(self):
        agent = GeneralAgent(DummyLLM())

        result = asyncio.run(
            agent.handle("hello", [], memory_context={"recent_turns": ["hi"]})
        )

        self.assertEqual(result, "ok")


if __name__ == "__main__":
    unittest.main()
