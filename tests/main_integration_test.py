import os
import subprocess
import tempfile
import unittest
from agentverse.agents.developer import DeveloperAgent
from agentverse.agents.manager import ManagerAgent
from agentverse.agents.security import SecurityAgent
from agentverse.llm import get_llm_client
from agentverse.message import TaskMessage
from agentverse.task import Task

class TestSecurityFeedbackLoop(unittest.TestCase):
    def setUp(self):
        self.llm_client = get_llm_client()
        self.developer = DeveloperAgent(name="Developer", description="Generates code.", llm_client=self.llm_client)
        self.security_agent = SecurityAgent(name="Security", description="Performs scans.", llm_client=self.llm_client)
        self.manager = ManagerAgent(
            name="Manager",
            description="Manages tasks.",
            agents=[self.developer, self.security_agent]
        )

    def test_security_vulnerability_reporting_and_correction(self):
        # Simulate vulnerability found
        vulnerability_desc = "Potential hardcoded credentials found in authenticate_user."
        recommendation = "Use environment variables or secure vault for credentials."
        
        # Security agent reports vulnerability
        report = self.security_agent.report_vulnerability(
            to="Manager",
            vulnerability_description=vulnerability_desc,
            recommendation=recommendation
        )
        
        # Verify report was generated
        self.assertIsNotNone(report)
        
        # Manager processes inbox
        self.manager.process_inbox()
        
        # Developer processes inbox to fix bug
        self.developer.process_inbox()
        
        # Verify that the developer has received the task (implicit in the flow)
        # In a real scenario, we would check the developer's task queue or state.

    def test_cli_project_init(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            orig_dir = os.getcwd()
            try:
                os.chdir(tmpdir)
                result = subprocess.run(
                    ['python', '-m', 'agentverse.cli', '--name', 'sample', '--requirements', 'req1,req2'],
                    capture_output=True,
                    text=True
                )
                self.assertEqual(result.returncode, 0, f"CLI failed with output: {result.stdout} stderr: {result.stderr}")
                project_path = os.path.join(tmpdir, 'sample')
                self.assertTrue(os.path.isdir(project_path), "Expected project folder was not created.")
                # Verify expected files exist in the project folder
                expected_files = ['requirements.txt', 'project.json']
                for filename in expected_files:
                    self.assertTrue(os.path.exists(os.path.join(project_path, filename)), f"Expected file {filename} missing.")
            finally:
                os.chdir(orig_dir)

    def test_openai_api_failure_handling(self):
        # Simulate OpenAI API failure during developer agent task execution
        # We mock the llm_client's generation/completion method to raise an exception.
        original_llm = self.developer.llm_client
        
        class FailingLLMClient:
            def generate(self, *args, **kwargs):
                raise Exception("OpenAI API rate limit or connection error")
            def invoke(self, *args, **kwargs):
                raise Exception("OpenAI API rate limit or connection error")
            def __call__(self, *args, **kwargs):
                raise Exception("OpenAI API rate limit or connection error")

        self.developer.llm_client = FailingLLMClient()
        
        task_msg = TaskMessage(
            sender="Manager",
            recipient="Developer",
            task_id="task-123",
            content="Write a function to add two numbers."
        )
        
        # Verify that handling the task catches the exception, logs/handles gracefully,
        # and doesn't crash the application, propagating or recording the failure appropriately.
        
        # We mock send_message to verify that an error message is sent to the manager
        sent_messages = []
        def mock_send_message(recipient, message):
            sent_messages.append((recipient, message))
        
        # Patch the agent's send_message method
        original_send_message = self.developer.send_message
        self.developer.send_message = mock_send_message
        
        try:
            self.developer.handle_task(task_msg)
            
            # Verify that an error message was sent
            self.assertTrue(len(sent_messages) > 0, "No error message was sent after API failure.")
            # Verify the message content (assuming it's an error message)
            self.assertIn("error", str(sent_messages[0][1]).lower())
            
        except Exception as e:
            self.fail(f"handle_task raised an exception unexpectedly: {e}")
        finally:
            self.developer.llm_client = original_llm
            self.developer.send_message = original_send_message
