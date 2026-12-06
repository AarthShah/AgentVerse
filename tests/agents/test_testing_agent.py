import unittest
from unittest.mock import MagicMock, patch

from agentverse.agents.testing import TestingAgent
from agentverse.message import ExecuteTestCasesMessage, TestExecutionResultMessage, BugReportMessage


class TestTestingAgent(unittest.TestCase):
    def test__init__(self):
        # Mock the LLM client
        mock_llm_client = MagicMock()

        # Initialize the TestingAgent
        agent = TestingAgent(llm_client=mock_llm_client)

        # Assert that the agent was initialized correctly
        self.assertEqual(agent.name, "TestingAgent")
        self.assertEqual(agent.description, "Generates test cases for code.")
        self.assertIs(agent.llm_client, mock_llm_client)

    def test_generate_test_cases(self):
        mock_llm_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = "def test_foo(): pass"
        mock_llm_client.invoke.return_value = mock_response

        agent = TestingAgent(llm_client=mock_llm_client)
        code = "def foo(): return 42"
        result = agent.generate_test_cases(code)

        self.assertEqual(result, ["def test_foo(): pass"])
        mock_llm_client.invoke.assert_called_once()

    def test_generate_multiple_test_cases(self):
        mock_llm_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = "def test_foo(): pass\ndef test_bar(): pass"
        mock_llm_client.invoke.return_value = mock_response

        agent = TestingAgent(llm_client=mock_llm_client)
        code = "def foo(): return 42\ndef bar(): return 0"
        result = agent.generate_test_cases(code)

        self.assertEqual(result, ["def test_foo(): pass", "def test_bar(): pass"])
        mock_llm_client.invoke.assert_called_once()

    def test_generate_test_cases_error_handling(self):
        mock_llm_client = MagicMock()
        mock_llm_client.invoke.side_effect = Exception("LLM Error")

        agent = TestingAgent(llm_client=mock_llm_client)
        code = "def foo(): return 42"
        result = agent.generate_test_cases(code)

        self.assertEqual(result, ["Error generating test cases."])
        mock_llm_client.invoke.assert_called_once()

    def test_execute_test_case(self):
        mock_llm_client = MagicMock()
        agent = TestingAgent(llm_client=mock_llm_client)
        test_case = "def test_foo(): assert foo() == 42"
        result = agent.execute_test_case(test_case)

        self.assertIsInstance(result, dict)
        self.assertIn("status", result)
        self.assertIn("details", result)

    def test_report_results(self):
        mock_llm_client = MagicMock()
        agent = TestingAgent(llm_client=mock_llm_client)
        results = [
            {"test": "test_foo", "status": "PASSED", "details": ""},
            {"test": "test_bar", "status": "FAILED", "details": "AssertionError"}
        ]
        report = agent.report_results(results)

        self.assertIsInstance(report, str)
        self.assertIn("test_foo", report)
        self.assertIn("PASSED", report)
        self.assertIn("test_bar", report)
        self.assertIn("FAILED", report)

    def test_report_bug(self):
        mock_llm_client = MagicMock()
        agent = TestingAgent(llm_client=mock_llm_client)
        failing_test_case = "def test_failing(): assert False"
        failure_output = "AssertionError: assert False"
        agent.send_message = MagicMock()

        agent.report_bug(to="ManagerAgent", failing_test_case=failing_test_case, failure_output=failure_output)

        agent.send_message.assert_called_once()
        sent_message = agent.send_message.call_args[0][0]
        self.assertIsInstance(sent_message, BugReportMessage)
        self.assertEqual(sent_message.to, "ManagerAgent")
        self.assertEqual(sent_message.failing_test_case, failing_test_case)
        self.assertEqual(sent_message.failure_output, failure_output)

    def test_process_inbox_execute_test_cases_pass(self):
        mock_llm_client = MagicMock()
        agent = TestingAgent(llm_client=mock_llm_client)

        message = ExecuteTestCasesMessage(
            sender="DeveloperAgent",
            recipient="TestingAgent",
            test_cases=["def test_foo(): assert True"]
        )
        agent.inbox = [message]

        agent.execute_test_case = MagicMock(return_value={"status": "PASSED", "details": ""})
        agent.report_results = MagicMock(return_value="Test Report: PASSED")
        agent.send_message = MagicMock()

        agent.process_inbox()

        agent.execute_test_case.assert_called_once_with("def test_foo(): assert True")
        agent.report_results.assert_called_once()
        agent.send_message.assert_called_once()
        sent_message = agent.send_message.call_args[0][0]
        self.assertIsInstance(sent_message, TestExecutionResultMessage)
        self.assertIn("PASSED", sent_message.content)

    def test_process_inbox_execute_test_cases_fail(self):
        mock_llm_client = MagicMock()
        agent = TestingAgent(llm_client=mock_llm_client)

        message = ExecuteTestCasesMessage(
            sender="DeveloperAgent",
            recipient="TestingAgent",
            test_cases=["def test_fail(): assert False"]
        )
        agent.inbox = [message]

        agent.execute_test_case = MagicMock(return_value={"status": "FAILED", "details": "AssertionError"})
        agent.report_results = MagicMock(return_value="Test Report: FAILED")
        agent.report_bug = MagicMock()
        agent.send_message = MagicMock()

        agent.process_inbox()

        agent.execute_test_case.assert_called_once_with("def test_fail(): assert False")
        agent.report_results.assert_called_once()
        agent.report_bug.assert_called_once()
        agent.send_message.assert_called_once()
        sent_bug_report_message = agent.report_bug.call_args[0][0]
        self.assertIsInstance(sent_bug_report_message, BugReportMessage)
        self.assertEqual(sent_bug_report_message.failing_test_case, "def test_fail(): assert False")
        self.assertEqual(sent_bug_report_message.failure_output, "AssertionError")
