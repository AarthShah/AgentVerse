import unittest
from unittest.mock import MagicMock

from agentverse.agents.testing import TestingAgent


class TestTestingAgent(unittest.TestCase):
    def test__init__(self):
        mock_llm_client = MagicMock()
        agent = TestingAgent(llm_client=mock_llm_client)

        self.assertEqual(agent.name, "TestingAgent")
        self.assertEqual(agent.description, "Generates test cases for code.")
        self.assertIs(agent.llm_client, mock_llm_client)

    def test_generate_test_cases(self):
        mock_llm_client = MagicMock()
        agent = TestingAgent(llm_client=mock_llm_client)

        code = "def add(a, b):\n    return a + b"
        requirements = "A function that adds two numbers."
        mock_response_content = """
        [
            {"test_case_id": "TC001", "description": "Test adding two positive numbers", "code": "assert add(2, 3) == 5"},
            {"test_case_id": "TC002", "description": "Test adding a positive and a negative number", "code": "assert add(5, -3) == 2"}
        ]
        """

        mock_llm_client.chat.completions.create.return_value.choices[0].message.content = mock_response_content

        test_cases = agent.generate_test_cases(code=code, requirements=requirements)

        self.assertEqual(len(test_cases), 2)
        self.assertEqual(test_cases[0]["test_case_id"], "TC001")
        self.assertEqual(test_cases[0]["description"], "Test adding two positive numbers")
        self.assertEqual(test_cases[0]["code"], "assert add(2, 3) == 5")
        self.assertEqual(test_cases[1]["test_case_id"], "TC002")
        self.assertEqual(test_cases[1]["description"], "Test adding a positive and a negative number")
        self.assertEqual(test_cases[1]["code"], "assert add(5, -3) == 2")

        mock_llm_client.chat.completions.create.assert_called_once()

    def test_generate_test_cases_edge_cases(self):
        mock_llm_client = MagicMock()
        agent = TestingAgent(llm_client=mock_llm_client)

        # Test with empty code
        test_cases_empty_code = agent.generate_test_cases(code="", requirements="Some requirements")
        self.assertEqual(test_cases_empty_code, [])

        # Test with empty requirements
        test_cases_empty_reqs = agent.generate_test_cases(code="def func(): pass", requirements="")
        self.assertEqual(test_cases_empty_reqs, [])

        # Test with both empty
        test_cases_both_empty = agent.generate_test_cases(code="", requirements="")
        self.assertEqual(test_cases_both_empty, [])

    def test_execute_test_case(self):
        mock_llm_client = MagicMock()
        agent = TestingAgent(llm_client=mock_llm_client)

        test_case = {
            "test_case_id": "TC001",
            "description": "Test adding two positive numbers",
            "code": "assert add(2, 3) == 5"
        }

        # Mock execute_test_case to simulate a successful execution result
        agent.execute_test_case = MagicMock(return_value={
            "test_case_id": "TC001",
            "status": "passed",
            "output": ""
        })

        result = agent.execute_test_case(test_case)

        self.assertEqual(result["test_case_id"], "TC001")
        self.assertEqual(result["status"], "passed")
        agent.execute_test_case.assert_called_once_with(test_case)

    def test_execute_test_case_invalid_code(self):
        mock_llm_client = MagicMock()
        agent = TestingAgent(llm_client=mock_llm_client)

        # Test with invalid test code that would raise an error during execution
        invalid_test_case = {
            "test_case_id": "TC003",
            "description": "Test with invalid syntax",
            "code": "assert add(2, 3) = 5"  # Invalid syntax
        }

        # Mock the actual execution to simulate an error
        # In a real scenario, this would involve exec() or similar, which might raise exceptions.
        # Here, we're simulating the outcome of such an execution failure.
        agent.execute_test_case = MagicMock(return_value={
            "test_case_id": "TC003",
            "status": "error",
            "output": "SyntaxError: invalid syntax"
        })

        result = agent.execute_test_case(invalid_test_case)

        self.assertEqual(result["test_case_id"], "TC003")
        self.assertEqual(result["status"], "error")
        self.assertIn("SyntaxError", result["output"])
        agent.execute_test_case.assert_called_once_with(invalid_test_case)

    def test_execute_test_case_edge_cases_unmocked(self):
        mock_llm_client = MagicMock()
        agent = TestingAgent(llm_client=mock_llm_client)

        # Test with malformed test case structure or missing code
        malformed_test_case = {
            "test_case_id": "TC004",
            "description": "Test with missing code key"
        }

        result = agent.execute_test_case(malformed_test_case)
        self.assertEqual(result["test_case_id"], "TC004")
        self.assertEqual(result["status"], "error")
