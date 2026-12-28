import unittest
from agentverse.agents.tech_registry import AgentRegistry
from agentverse.agents import Agent
from agentverse.message import Message

class DummyAgent(Agent):
    def __init__(self, name: str, description: str):
        super().__init__(name, description)

    def process_message(self, message: Message) -> None:
        pass


class TestAgentRegistry(unittest.TestCase):
    def setUp(self):
        self.registry = AgentRegistry()

    def test_register_and_list_agents(self):
        self.registry.register("dummy", DummyAgent)
        agents = self.registry.list_agents()
        self.assertIn("dummy", agents)

    def test_get_agent_class(self):
        self.registry.register("dummy", DummyAgent)
        agent_cls = self.registry.get_agent_class("dummy")
        self.assertEqual(agent_cls, DummyAgent)

    def test_registry_with_langchain_compatibility(self):
        self.registry.register("dummy", DummyAgent)
        agent_instance = self.registry.get_agent_class("dummy")(name="Test", description="Desc")
        self.assertIsInstance(agent_instance, Agent)


if __name__ == "__main__":
    unittest.main()
