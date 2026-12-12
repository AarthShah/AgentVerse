from tests.agents.base import AgentTestBase
from agentverse.agents.manager import ManagerAgent

class TestManagerAgent(AgentTestBase):
    def test_placeholder(self):
        manager = ManagerAgent(name="Manager", description="Project Manager")
        assert manager.name == "Manager"
