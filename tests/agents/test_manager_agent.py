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

    def test_process_inbox(self):
        manager = ManagerAgent(name="Manager", description="Project Manager")
        mock_message_content = {
            "type": "create_task",
            "payload": {
                "project": {"name": "New Feature", "description": "Implement user authentication"}
            }
        }
        # Assuming Message is a class that can be instantiated or mocked
        # If Message is a simple dict, this part might need adjustment
        class MockMessage:
            def __init__(self, content):
                self.content = content

        mock_message = MockMessage(content=mock_message_content)

        # The process_inbox method is expected to return a response or modify internal state.
        # For this test, we'll assume it returns a confirmation or the created task details.
        # We need to know the expected output of process_inbox for a 'create_task' message.
        # Based on the create_task test, it returns a task dictionary.
        response = manager.process_inbox(message=mock_message)

        assert response is not None
        assert "id" in response
        assert "assignee" in response
        assert "project" in response
        assert response["project"]["name"] == "New Feature"
        assert response["project"]["description"] == "Implement user authentication"
