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

    def test_handle_bug_report(self):
        manager = ManagerAgent(name="Manager", description="Project Manager")
        bug_report_content = {
            "type": "bug_report",
            "payload": {
                "failing_test_case": "test_login_failure",
                "failure_output": "AssertionError: Expected login success, got failure.",
                "reporter": "TestingAgent"
            }
        }

        class MockBugReportMessage:
            def __init__(self, content):
                self.content = content

        mock_bug_report_message = MockBugReportMessage(content=bug_report_content)

        response = manager.process_inbox(message=mock_bug_report_message)

        assert response is not None
        assert "id" in response
        assert "assignee" in response
        assert "project" in response
        assert "dependencies" in response
        assert response["project"]["name"] == "Bug Fix"
        assert "Bug fix for: test_login_failure" in response["project"]["description"]
        assert response["assignee"] == "DeveloperAgent" # Assuming DeveloperAgent is the default assignee for bug fixes
        assert len(response["dependencies"]) == 0 # Assuming bug fixes don't have dependencies initially

    def test_task_dependencies(self):
        manager = ManagerAgent(name="Manager", description="Project Manager")
        task1 = manager.create_task(project_context={"name": "Task 1", "description": "Foundation"})
        task2 = manager.create_task(
            project_context={"name": "Task 2", "description": "Depends on Task 1"},
            dependencies=[task1["id"]]
        )

        assert task2 is not None
        assert "dependencies" in task2
        assert task1["id"] in task2["dependencies"]
        
        # Verify that independent or dependent task assignment sequence respects dependencies
        next_task = manager.get_next_task()
        assert next_task["id"] == task1["id"]

    def test_handle_vulnerability_report(self):
        manager = ManagerAgent(name="Manager", description="Project Manager")
        vulnerability_report_content = {
            "type": "vulnerability_report",
            "payload": {
                "vulnerability": "SQL Injection",
                "details": "Unsanitized input in query parameter",
                "reporter": "SecurityAgent"
            }
        }

        class MockVulnerabilityReportMessage:
            def __init__(self, content):
                self.content = content

        mock_vuln_message = MockVulnerabilityReportMessage(content=vulnerability_report_content)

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
