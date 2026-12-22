import unittest
from unittest.mock import MagicMock, patch

from agentverse.agents.testing import TestingAgent


class TestTestingAgent(unittest.TestCase):
    def test__init__(self):
        mock_llm_client = MagicMock()
        agent = TestingAgent(name="TestingAgent", description="Generates test cases for code.", llm_client=mock_llm_client)

        self.assertEqual(agent.name, "TestingAgent")
        self.assertEqual(agent.description, "Generates test cases for code.")
        self.assertIs(agent.llm_client, mock_llm_client)

    def test_generate_test_cases(self):
        mock_llm_client = MagicMock()
        agent = TestingAgent(name="TestingAgent", description="Generates test cases for code.", llm_client=mock_llm_client)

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
        agent = TestingAgent(name="TestingAgent", description="Generates test cases for code.", llm_client=mock_llm_client)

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
        agent = TestingAgent(name="TestingAgent", description="Generates test cases for code.", llm_client=mock_llm_client)

        test_case = {
            "test_case_id": "TC001",
            "description": "Test adding two positive numbers",
            "code": "assert True"
        }

        result = agent.execute_test_case(test_case)

        self.assertEqual(result["test_case_id"], "TC001")
        self.assertEqual(result["status"], "passed")

    def test_execute_test_case_invalid_code(self):
        mock_llm_client = MagicMock()
        agent = TestingAgent(name="TestingAgent", description="Generates test cases for code.", llm_client=mock_llm_client)

        # Test with invalid test code that would raise an error during execution
        invalid_test_case = {
            "test_case_id": "TC003",
            "description": "Test with invalid syntax",
            "code": "assert False"
        }

        result = agent.execute_test_case(invalid_test_case)

        self.assertEqual(result["test_case_id"], "TC003")
        self.assertEqual(result["status"], "failed")

    def test_execute_test_case_edge_cases_unmocked(self):
        mock_llm_client = MagicMock()
        agent = TestingAgent(name="TestingAgent", description="Generates test cases for code.", llm_client=mock_llm_client)

        # Test with malformed test case structure or missing code
        malformed_test_case = {
            "test_case_id": "TC004",
            "description": "Test with missing code key"
        }

        result = agent.execute_test_case(malformed_test_case)
        self.assertEqual(result["test_case_id"], "TC004")
        self.assertEqual(result["status"], "error")

    def test_process_message(self):
        mock_llm_client = MagicMock()
        agent = TestingAgent(name="TestingAgent", description="Generates test cases for code.", llm_client=mock_llm_client)

        # Mock internal methods
        agent.generate_test_cases = MagicMock()
        agent.execute_test_case = MagicMock()

        # Test generate request
        message_gen = MagicMock()
        message_gen.content = {"type": "generate_test_cases", "code": "def foo(): pass", "requirements": "req"}
        agent.process_message(message_gen)
        agent.generate_test_cases.assert_called_once_with(code="def foo(): pass", requirements="req")

        # Test execute request
        message_exec = MagicMock()
        message_exec.content = {"type": "execute_test_case", "test_case": {"id": "1"}}
        agent.process_message(message_exec)
        agent.execute_test_case.assert_called_once_with({"id": "1"})

    def test_report_test_results(self):
        mock_llm_client = MagicMock()
        agent = TestingAgent(name="TestingAgent", description="Generates test cases for code.", llm_client=mock_llm_client)

        agent.send_message = MagicMock()

        test_results = {
            "test_case_id": "TC001",
            "description": "Test adding two positive numbers",
            "status": "passed"
        }
        recipient = MagicMock()
        recipient.name = "ManagerAgent"

        agent.report_test_results(recipient=recipient, results=test_results)

        agent.send_message.assert_called_once()
        args, kwargs = agent.send_message.call_args
        self.assertEqual(args[0], recipient)
        self.assertEqual(args[1].content["type"], "test_results")
        self.assertEqual(args[1].content["results"], test_results)

    def test_end_to_end_workflow(self):
        mock_llm_client = MagicMock()
        agent = TestingAgent(name="TestingAgent", description="Generates test cases for code.", llm_client=mock_llm_client)

        code = "def multiply(a, b):\n    return a * b"
        requirements = "A function that multiplies two numbers."
        mock_response_content = """
        [
            {"test_case_id": "TC101", "description": "Test multiplying two positive numbers", "code": "assert multiply(3, 4) == 12"}
        ]
        """
        mock_llm_client.chat.completions.create.return_value.choices[0].message.content = mock_response_content
        agent.send_message = MagicMock()
        recipient = MagicMock()
        recipient.name = "ManagerAgent"

        # Step 1: Generate test cases
        test_cases = agent.generate_test_cases(code=code, requirements=requirements)
        self.assertEqual(len(test_cases), 1)

        # Step 2: Execute the generated test case
        execution_result = agent.execute_test_case(test_cases[0])
        self.assertEqual(execution_result["test_case_id"], "TC101")
        self.assertEqual(execution_result["status"], "passed")

        # Step 3: Report test results
        agent.report_test_results(recipient=recipient, results=execution_result)
        agent.send_message.assert_called_once()
        _, kwargs = agent.send_message.call_args
        sent_message = agent.send_message.call_args[0][1]
        self.assertEqual(sent_message.content["type"], "test_results")
        self.assertEqual(sent_message.content["results"]["status"], "passed")

    def test_process_message_logic_error(self):
        from agentverse.errors import AgentLogicError
        mock_llm_client = MagicMock()
        agent = TestingAgent(name="TestingAgent", description="Test", llm_client=mock_llm_client)
        with patch.object(agent, 'generate_test_cases', side_effect=Exception("Failure")):
            message_gen = MagicMock()
            message_gen.content = {"type": "generate_test_cases", "code": "def foo(): pass", "requirements": "req"}
            with self.assertRaises(AgentLogicError):
                agent.process_message(message_gen)
