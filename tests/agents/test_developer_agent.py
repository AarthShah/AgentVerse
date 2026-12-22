import unittest
from unittest.mock import MagicMock, patch
from agentverse.agents.developer import DeveloperAgent
from agentverse.message import TaskMessage, BugReportMessage, VulnerabilityReportMessage, TechnologySuggestionMessage

class TestDeveloperAgent(unittest.TestCase):
    def setUp(self):
        self.mock_llm_client = MagicMock()
        self.agent = DeveloperAgent(
            name="Developer",
            description="A developer agent",
            llm_client=self.mock_llm_client
        )

    def test_generate_code(self):
        self.mock_llm_client.chat.completions.create.return_value.choices[0].message.content = (
            "print('Hello, World!')"
        )

        instruction = "Write a python script that prints Hello, World!"
        code = self.agent.generate_code(instruction)

        self.assertEqual(code, "print('Hello, World!')")
        self.mock_llm_client.chat.completions.create.assert_called_once()

    def test_generate_code_exception_fallback(self):
        self.mock_llm_client.chat.completions.create.side_effect = Exception("API error")
        instruction = "Write a python script that prints Hello, World!"
        code = self.agent.generate_code(instruction)
        self.assertEqual(code, "# Placeholder code\npass")
        self.mock_llm_client.chat.completions.create.assert_called_once()

    def test_generate_code_malformed_input(self):
        self.mock_llm_client.chat.completions.create.return_value.choices[0].message.content = (
            "def broken_function(:\n    syntax error here"
        )
        instruction = "Write a broken function"
        code = self.agent.generate_code(instruction)
        self.assertEqual(code, "def broken_function(:\n    syntax error here")
        self.mock_llm_client.chat.completions.create.assert_called_once()

    def test_generate_code_syntax_validation(self):
        self.mock_llm_client.chat.completions.create.return_value.choices[0].message.content = (
            "x = 10\ny = 20\nprint(x + y)"
        )
        instruction = "Add two numbers"
        code = self.agent.generate_code(instruction)
        try:
            compile(code, '<string>', 'exec')
        except SyntaxError:
            self.fail("Generated code is not syntactically correct.")
        self.mock_llm_client.chat.completions.create.assert_called_once()

    def test_generate_code_with_class_definition(self):
        self.mock_llm_client.chat.completions.create.return_value.choices[0].message.content = (
            "class MyClass:\n    def __init__(self, value):\n        self.value = value\n\n    def get_value(self):\n        return self.value"
        )
        instruction = "Define a Python class named MyClass with a constructor and a getter method."
        code = self.agent.generate_code(instruction)

        self.assertIsInstance(code, str)
        try:
            compile(code, '<string>', 'exec')
        except SyntaxError:
            self.fail("Generated code has a syntax error.")
        
        self.mock_llm_client.chat.completions.create.assert_called_once()

    def test_fix_bug(self):
        bug_msg = BugReportMessage(
            sender="TestingAgent",
            receiver="Developer",
            content="Bug found: ZeroDivisionError in calculate function",
            stack_trace="ZeroDivisionError: division by zero"
        )
        self.agent.inbox = [bug_msg]

        corrected_code = "def calculate(a, b):\n    if b == 0:\n        return 0\n    return a / b"
        self.mock_llm_client.chat.completions.create.return_value.choices[0].message.content = corrected_code

        from unittest.mock import patch
        with patch.object(self.agent, 'send_message') as mock_send:
            self.agent.process_inbox()

        self.mock_llm_client.chat.completions.create.assert_called_once()
        
        # Verify syntax
        try:
            compile(corrected_code, '<string>', 'exec')
        except SyntaxError:
            self.fail("Generated code is not syntactically correct.")

        called_args = self.mock_llm_client.chat.completions.create.call_args
        prompt = called_args.kwargs.get("messages", called_args[0][0] if called_args[0] else [])[0]["content"]
        self.assertIn("ZeroDivisionError", prompt)
        mock_send.assert_called_once()

    def test_process_inbox_task_and_technology_messages(self):
        from unittest.mock import patch
        
        # Setup messages in inbox
        tech_msg = TechnologySuggestionMessage(
            sender="ResearchAgent",
            receiver="Developer",
            content="Use Python and Flask"
        )
        task_msg = TaskMessage(
            sender="ManagerAgent",
            receiver="Developer",
            content="Create a web endpoint"
        )
        self.agent.inbox = [tech_msg, task_msg]

        self.mock_llm_client.chat.completions.create.return_value.choices[0].message.content = (
            "from flask import Flask\napp = Flask(__name__)"
        )

        with patch.object(self.agent, 'send_message') as mock_send:
            self.agent.process_inbox()

        self.mock_llm_client.chat.completions.create.assert_called_once()
        # Verify the prompt included the technology stack info
        called_args = self.mock_llm_client.chat.completions.create.call_args
        prompt = called_args.kwargs.get("messages", called_args[0][0] if called_args[0] else [])[0]["content"]
        self.assertIn("Python and Flask", prompt)
        self.assertIn("Create a web endpoint", prompt)
        mock_send.assert_called_once()

    def test_process_inbox_task_message_only(self):
        from unittest.mock import patch
        
        task_msg = TaskMessage(
            sender="ManagerAgent",
            receiver="Developer",
            content="Create a simple API"
        )
        self.agent.inbox = [task_msg]

        self.mock_llm_client.chat.completions.create.return_value.choices[0].message.content = (
            "def api_func():\n    pass"
        )

        with patch.object(self.agent, 'send_message') as mock_send:
            self.agent.process_inbox()

        self.mock_llm_client.chat.completions.create.assert_called_once()
        # Verify the prompt included only the task description
        called_args = self.mock_llm_client.chat.completions.create.call_args
        prompt = called_args.kwargs.get("messages", called_args[0][0] if called_args[0] else [])[0]["content"]
        self.assertIn("Create a simple API", prompt)
        self.assertNotIn("technology stack", prompt.lower())
        mock_send.assert_called_once()

    def test_process_inbox_task_message_with_technology(self):
        from unittest.mock import patch
        
        tech_msg = TechnologySuggestionMessage(
            sender="ResearchAgent",
            receiver="Developer",
            content="Use FastAPI"
        )
        task_msg = TaskMessage(
            sender="ManagerAgent",
            receiver="Developer",
            content="Build a user authentication endpoint"
        )
        self.agent.inbox = [tech_msg, task_msg]

        self.mock_llm_client.chat.completions.create.return_value.choices[0].message.content = (
            "from fastapi import FastAPI\napp = FastAPI()"
        )

        with patch.object(self.agent, 'send_message') as mock_send:
            self.agent.process_inbox()

        self.mock_llm_client.chat.completions.create.assert_called_once()
        # Verify the prompt included the technology stack info
        called_args = self.mock_llm_client.chat.completions.create.call_args
        prompt = called_args.kwargs.get("messages", called_args[0][0] if called_args[0] else [])[0]["content"]
        self.assertIn("Use FastAPI", prompt)
        self.assertIn("Build a user authentication endpoint", prompt)
        mock_send.assert_called_once()

    def test_fix_bug(self):
        bug_msg = BugReportMessage(
            sender="TestingAgent",
            receiver="Developer",
            content="Bug found: ZeroDivisionError in calculate function",
            stack_trace="ZeroDivisionError: division by zero"
        )
        self.agent.inbox = [bug_msg]

        self.mock_llm_client.chat.completions.create.return_value.choices[0].message.content = (
            "def calculate(a, b):\n    if b == 0:\n        return 0\n    return a / b"
        )

        from unittest.mock import patch
        with patch.object(self.agent, 'send_message') as mock_send:
            self.agent.process_inbox()

        self.mock_llm_client.chat.completions.create.assert_called_once()
        called_args = self.mock_llm_client.chat.completions.create.call_args
        prompt = called_args.kwargs.get("messages", called_args[0][0] if called_args[0] else [])[0]["content"]
        self.assertIn("ZeroDivisionError", prompt)
        mock_send.assert_called_once()

    def test_fix_vulnerability(self):
        vuln_msg = VulnerabilityReportMessage(
            sender="SecurityAgent",
            receiver="Developer",
            content="Vulnerability found: SQL Injection in user query function",
            vulnerability_details="Unescaped user input in raw SQL query"
        )
        self.agent.inbox = [vuln_msg]

        self.mock_llm_client.chat.completions.create.return_value.choices[0].message.content = (
            "def get_user(db, username):\n    return db.execute('SELECT * FROM users WHERE username = ?', (username,))"
        )

        from unittest.mock import patch
        with patch.object(self.agent, 'send_message') as mock_send:
            self.agent.process_inbox()

        self.mock_llm_client.chat.completions.create.assert_called_once()
        called_args = self.mock_llm_client.chat.completions.create.call_args
        prompt = called_args.kwargs.get("messages", called_args[0][0] if called_args[0] else [])[0]["content"]
        self.assertIn("SQL Injection", prompt)
        mock_send.assert_called_once()

    def test_process_message_logic_error(self):
        from agentverse.errors import AgentLogicError
        task_msg = TaskMessage(sender="ManagerAgent", receiver="Developer", content="Create an endpoint")
        self.agent.inbox = [task_msg]
        with patch.object(self.agent, 'generate_code', side_effect=Exception("LLM failure")):
            with self.assertRaises(AgentLogicError):
                self.agent.process_inbox()


if __name__ == "__main__":
    unittest.main()
