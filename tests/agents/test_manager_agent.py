from tests.agents.base import AgentTestBase
from agentverse.agents.manager import ManagerAgent

class TestManagerAgent(AgentTestBase):
    def test_placeholder(self):
        manager = ManagerAgent(name="Manager", description="Project Manager")
        assert manager.name == "Manager"

    def test_create_task(self):
        manager = ManagerAgent(name="Manager", description="Project Manager")
        project_context = {"name": "New Feature", "description": "Implement user authentication"}
        task = manager.create_task(project_context=project_context)

        assert task is not None
        assert "id" in task
        assert "assignee" in task
        assert "project" in task
        assert task["project"]["name"] == "New Feature"
        assert task["project"]["description"] == "Implement user authentication"
