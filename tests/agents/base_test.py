import unittest
from agentverse.agents import Agent
from agentverse.message import Message

class ConcreteAgent(Agent):
    def __init__(self, name: str, description: str):
        super().__init__(name, description)

    def process_message(self, message: Message) -> None:
        pass


class TestAgentBase(unittest.TestCase):
    def test_agent_initialization(self):
        agent = ConcreteAgent(name="TestAgent", description="A test agent.")
        self.assertEqual(agent.name, "TestAgent")
        self.assertEqual(agent.description, "A test agent.")


if __name__ == "__main__":
    unittest.main()
