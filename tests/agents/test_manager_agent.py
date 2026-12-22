import pytest
from unittest.mock import patch
from tests.agents.base import AgentTestBase
from agentverse.agents.manager import ManagerAgent

class MockMessage:
    def __init__(self, content):
        self.content = content

class TestManagerAgent(AgentTestBase):
    @pytest.fixture
    def manager(self):
        return ManagerAgent(name="Manager", description="Project Manager")

    def test_manager_initialization(self, manager):
        assert manager.name == "Manager"
        assert manager.description == "Project Manager"

    def test_create_task(self, manager):
        project_context = {"name": "New Feature", "description": "Implement user authentication"}
        task = manager.create_task(project_context=project_context)

        assert task is not None
        assert "id" in task
        assert "assignee" in task
        assert "project" in task
        assert task["project"]["name"] == "New Feature"
        assert task["project"]["description"] == "Implement user authentication"

    def test_process_inbox_create_task(self, manager):
        mock_message_content = {
            "type": "create_task",
            "payload": {
                "project": {"name": "New Feature", "description": "Implement user authentication"}
            }
        }
        mock_message = MockMessage(content=mock_message_content)
        response = manager.process_inbox(message=mock_message)

        assert response is not None
        assert "id" in response
        assert "assignee" in response
        assert "project" in response
        assert response["project"]["name"] == "New Feature"
        assert response["project"]["description"] == "Implement user authentication"

    def test_process_inbox_bug_report(self, manager):
        bug_report_content = {
            "type": "bug_report",
            "payload": {
                "failing_test_case": "test_login_failure",
                "failure_output": "AssertionError: Expected login success, got failure.",
                "reporter": "TestingAgent"
            }
        }
        mock_bug_report_message = MockMessage(content=bug_report_content)
        response = manager.process_inbox(message=mock_bug_report_message)

        assert response is not None
        assert "id" in response
        assert "assignee" in response
        assert "project" in response
        assert "dependencies" in response
        assert response["project"]["name"] == "Bug Fix"
        assert "Bug fix for: test_login_failure" in response["project"]["description"]
        assert response["assignee"] == "DeveloperAgent"
        assert len(response["dependencies"]) == 0

    def test_process_inbox_vulnerability_report(self, manager):
        vulnerability_report_content = {
            "type": "vulnerability_report",
            "payload": {
                "vulnerability": "SQL Injection",
                "details": "Unsanitized input in query parameter",
                "reporter": "SecurityAgent"
            }
        }
        mock_vuln_message = MockMessage(content=vulnerability_report_content)
        response = manager.process_inbox(message=mock_vuln_message)

        assert response is not None
        assert "id" in response
        assert "assignee" in response
        assert "project" in response
        assert "dependencies" in response
        assert response["project"]["name"] == "Security Vulnerability Fix"
        assert "SQL Injection" in response["project"]["description"]
        assert "Unsanitized input in query parameter" in response["project"]["description"]
        assert response["assignee"] == "DeveloperAgent"
        assert len(response["dependencies"]) == 0

    def test_task_dependencies(self, manager):
        task1 = manager.create_task(project_context={"name": "Task 1", "description": "Foundation"})
        task2 = manager.create_task(
            project_context={"name": "Task 2", "description": "Depends on Task 1"},
            dependencies=[task1["id"]]
        )

        assert task2 is not None
        assert "dependencies" in task2
        assert task1["id"] in task2["dependencies"]
        
        next_task = manager.get_next_task()
        assert next_task["id"] == task1["id"]

    def test_process_message_logic_error(self, manager):
        from agentverse.errors import AgentLogicError
        with patch.object(manager, 'create_task', side_effect=Exception("Internal error")):
            mock_message = MockMessage(content={"type": "create_task", "payload": {"project": {"name": "Test"}}})
            with pytest.raises(AgentLogicError):
                manager.process_message(mock_message)
