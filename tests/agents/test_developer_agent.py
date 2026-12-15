import unittest
from unittest.mock import MagicMock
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

    def test_generate_code_syntax_check(self):
        self.mock_llm_client.chat.completions.create.return_value.choices[0].message.content = (
            "def my_function():\n    print('This is a valid function.')"
        )
        instruction = "Define a simple Python function."
        code = self.agent.generate_code(instruction)
        
        # Assert that the generated code is a string
        self.assertIsInstance(code, str)
        
        # Attempt to compile the code to check for syntax errors
        try:
            compile(code, '<string>', 'exec')
        except SyntaxError:
            self.fail("Generated code has a syntax error.")
        
        self.mock_llm_client.chat.completions.create.assert_called_once()


    def test_generate_code_with_technology_stack(self):
        tech_message = TechnologySuggestionMessage(
            sender="ResearchAgent",
            receiver="Developer",
            content="Use Python and Flask for a web server.",
        )
        self.agent.inbox.append(tech_message)

        self.mock_llm_client.chat.completions.create.return_value.choices[0].message.content = (
            "from flask import Flask\napp = Flask(__name__)\n\n@app.route('/')\ndef hello():\n    return 'Hello, World!'\n\nif __name__ == '__main__':\n    app.run(debug=True)"
        )

        # We need to call process_inbox to trigger code generation with the technology stack
        from unittest.mock import patch
        with patch.object(self.agent, 'send_message') as mock_send:
            self.agent.process_inbox()

        self.mock_llm_client.chat.completions.create.assert_called_once()
        
        # Check if the generated code includes Flask
        called_args = self.mock_llm_client.chat.completions.create.call_args
        prompt = called_args.kwargs.get("messages", called_args[0][0] if called_args[0] else [])[0]["content"]
        self.assertIn("Use Python and Flask for a web server.", prompt)
        self.assertIn("technology_stack=['Python', 'Flask']", prompt)
        mock_send.assert_called_once()

        instruction = "Write a python script that prints Hello, World!"
        code = self.agent.generate_code(instruction)

        self.assertEqual(code, "# Placeholder code\npass")
        self.mock_llm_client.chat.completions.create.assert_called_once()


    def test_generate_code_exception_fallback_again(self):
        self.mock_llm_client.chat.completions.create.side_effect = Exception("Another error")

        instruction = "Write a python script that prints Hello, World!"
        code = self.agent.generate_code(instruction)

        self.assertEqual(code, "# Placeholder code\npass")
        self.mock_llm_client.chat.completions.create.assert_called_once()

    def test_generate_code_empty_instruction(self):
        self.mock_llm_client.chat.completions.create.return_value.choices[0].message.content = (
            "# Empty instruction handled\npass"
        )

        instruction = ""
        code = self.agent.generate_code(instruction)

        self.assertEqual(code, "# Empty instruction handled\npass")
        self.mock_llm_client.chat.completions.create.assert_called_once()

    def test_generate_code_none_instruction(self):
        self.mock_llm_client.chat.completions.create.side_effect = Exception("Invalid instruction")

        code = self.agent.generate_code(None)

        self.assertEqual(code, "# Placeholder code\npass")
        self.mock_llm_client.chat.completions.create.assert_called_once()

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


if __name__ == "__main__":
    unittest.main()
