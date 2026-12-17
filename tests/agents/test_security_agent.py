import pytest
from unittest.mock import MagicMock

from agentverse.agents.security import SecurityAgent
from agentverse.message import Message, VulnerabilityReportMessage

class TestSecurityAgent:
    def test_security_agent_initialization(self):
        """Test that the SecurityAgent can be initialized correctly."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        assert agent.name == "SecurityAgent"
        assert agent.description == "Scans code for potential security vulnerabilities."
        assert agent.llm_client == llm_client

    def test_scan_hardcoded_secret(self):
        """Test that submitting code with a hard-coded secret detects hardcoded_secret and line number."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        code_to_scan = "API_KEY = 'secret123'\nprint('hello')"
        report = agent.scan_for_vulnerabilities(code_to_scan)
        
        # Depending on return type (dict or object or string), check for vulnerability info
        if isinstance(report, dict):
            vulns = report.get("vulnerabilities", [])
        else:
            vulns = getattr(report, "vulnerabilities", [])

        assert any(
            v.get("type") == "hardcoded_secret" and v.get("line") == 1
            if isinstance(v, dict) else getattr(v, "type", None) == "hardcoded_secret" and getattr(v, "line", None) == 1
            for v in vulns
        )

    def test_scan_clean_code(self):
        """Test that submitting clean code returns an empty vulnerabilities list."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        code_to_scan = "x = 1\ny = 2\nprint(x + y)"
        report = agent.scan_for_vulnerabilities(code_to_scan)
        
        if isinstance(report, dict):
            vulns = report.get("vulnerabilities", [])
        else:
            vulns = getattr(report, "vulnerabilities", [])

        assert len(vulns) == 0

    def test_vulnerability_report_message_emitted(self):
        """Test that the VulnerabilityReportMessage is correctly emitted when handling a message."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        
        # Mock send_message or verify message emission mechanism
        agent.send_message = MagicMock()
        
        message = Message(sender="TestSender", recipient="SecurityAgent", content={"code": "API_KEY = 'secret123'"})
        agent.handle_message(message)
        
        agent.send_message.assert_called_once()
        sent_message = agent.send_message.call_args[0][1] # Get the second argument of the call which is the message object
        assert isinstance(sent_message, VulnerabilityReportMessage)
        assert sent_message.content["vulnerability"]["type"] == "hardcoded_secret"
        assert sent_message.content["vulnerability"]["line"] == 1
        
    def test_report_vulnerability(self):
        """Test that report_vulnerability emits the correct message."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        agent.send_message = MagicMock()

        vulnerability_details = {
            "type": "sql_injection",
            "line": 10,
            "description": "Potential SQL injection vulnerability found.",
            "code_snippet": "SELECT * FROM users WHERE id = '" + "malicious_input" + "'"
        }
        affected_code = "code_line_1\ncode_line_2"

        agent.report_vulnerability(vulnerability_details, affected_code)

        agent.send_message.assert_called_once()
        sent_message = agent.send_message.call_args[0][1] # Get the second argument of the call which is the message object

        assert isinstance(sent_message, VulnerabilityReportMessage)
        assert sent_message.recipient == "ManagerAgent"
        assert sent_message.sender == "SecurityAgent"
        assert sent_message.content["vulnerability"] == vulnerability_details
        assert sent_message.content["affected_code"] == affected_code

    def test_detect_vulnerabilities_mocked_llm(self):
        """Test that detect_vulnerabilities processes code and returns structured vulnerabilities using a mocked LLM response."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)

        # Mock the LLM's response to simulate detection of vulnerabilities
        mock_llm_response = {
            "vulnerabilities": [
                {"type": "xss", "line": 5, "description": "Potential cross-site scripting vulnerability."},
                {"type": "sql_injection", "line": 12, "description": "Potential SQL injection vulnerability."}
            ]
        }
        llm_client.chat.completions.create.return_value.choices[0].message.content = str(mock_llm_response)

        code_to_scan = "def my_func():\n    # some code\n    print('hello') # line 3\n    unsafe_input = request.args.get('input') # line 4\n    html_content = f'<p>{unsafe_input}</p>' # line 5\n    # more code\n    db.execute(f\"SELECT * FROM users WHERE id = {user_id}\") # line 7"
        
        vulnerabilities = agent.detect_vulnerabilities(code_to_scan)

        # Assert that the LLM was called with the code
        llm_client.chat.completions.create.assert_called_once()
        
        # Assert that the returned vulnerabilities are structured correctly
        assert isinstance(vulnerabilities, dict)
        assert "vulnerabilities" in vulnerabilities
        assert len(vulnerabilities["vulnerabilities"]) == 2
        
        # Check the first vulnerability
        vuln1 = vulnerabilities["vulnerabilities"][0]
        assert vuln1["type"] == "xss"
        assert vuln1["line"] == 5
        assert vuln1["description"] == "Potential cross-site scripting vulnerability."

        # Check the second vulnerability
        vuln2 = vulnerabilities["vulnerabilities"][1]
        assert vuln2["type"] == "sql_injection"
        assert vuln2["line"] == 12 # Note: LLM might re-calculate line numbers based on its own parsing. This test assumes the mock response is accurate.
        assert vuln2["description"] == "Potential SQL injection vulnerability."

    def test_detect_vulnerabilities_empty_code(self):
        """Test that detect_vulnerabilities returns an empty list for empty code input."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        code_to_scan = ""
        
        vulnerabilities = agent.detect_vulnerabilities(code_to_scan)
        
        # Assert that the LLM was not called for empty code
        llm_client.chat.completions.create.assert_not_called()
        
        # Assert that an empty list is returned
        assert vulnerabilities == {"vulnerabilities": []}

    def test_process_message_non_security_related(self):
        """
        Test that process_message handles non-security-related messages gracefully
        without attempting vulnerability detection.
        """
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        agent.send_message = MagicMock()
        agent.detect_vulnerabilities = MagicMock()

        # Message not containing 'code' or other security-relevant keys
        message = Message(sender="StatusAgent", recipient="SecurityAgent", content={"status": "All systems nominal"})

        agent.process_message(message)

        # Assert that detect_vulnerabilities was NOT called
        agent.detect_vulnerabilities.assert_not_called()

        # Assert that send_message was called with an acknowledgment
        agent.send_message.assert_called_once()
        sent_message = agent.send_message.call_args[0][1]
        assert isinstance(sent_message, Message)
        assert sent_message.recipient == "StatusAgent"
        assert sent_message.content == "No security analysis needed for this message."

    def test_process_message_with_vulnerabilities(self):
        """
        Test that process_message correctly handles a message, detects vulnerabilities,
        and emits a VulnerabilityReportMessage.
        """
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        agent.send_message = MagicMock()
        agent.detect_vulnerabilities = MagicMock()

        # Mock the output of detect_vulnerabilities
        mock_vulnerabilities = {
            "vulnerabilities": [
                {"type": "xss", "line": 10, "description": "Potential XSS vulnerability."},
                {"type": "command_injection", "line": 25, "description": "Potential command injection."}
            ]
        }
        agent.detect_vulnerabilities.return_value = mock_vulnerabilities

        # Create a sample message that would trigger vulnerability scanning
        code_to_scan = "print('This is some code.')\nsome_user_input = request.args.get('data')\nexecute_command(some_user_input)"
        message = Message(sender="DeveloperAgent", recipient="SecurityAgent", content={"code": code_to_scan})

        # Call the method under test
        agent.process_message(message)

        # Assert that detect_vulnerabilities was called with the correct code
        agent.detect_vulnerabilities.assert_called_once_with(code_to_scan)

        # Assert that send_message was called once with the correct message type and content
        agent.send_message.assert_called_once()
        sent_message = agent.send_message.call_args[0][1] # Get the message object passed to send_message

        assert isinstance(sent_message, VulnerabilityReportMessage)
        assert sent_message.recipient == "DeveloperAgent" # Should report back to the sender
        assert sent_message.sender == "SecurityAgent"
        assert sent_message.content["vulnerabilities"] == mock_vulnerabilities["vulnerabilities"]

    def test_detect_vulnerabilities_malformed_llm_response(self):
        """Test that detect_vulnerabilities handles malformed or non-JSON LLM responses gracefully."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)

        # Mock the LLM's response to return invalid/malformed text instead of valid JSON/dict structure
        llm_client.chat.completions.create.return_value.choices[0].message.content = "Not a valid JSON response"

        code_to_scan = "print('test')"
        vulnerabilities = agent.detect_vulnerabilities(code_to_scan)

        llm_client.chat.completions.create.assert_called_once()
        assert vulnerabilities == {"vulnerabilities": []}

    def test_detect_vulnerabilities_invalid_code(self):
        """Test that detect_vulnerabilities handles potentially invalid code input gracefully."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        
        # Mock LLM to return an error or unexpected format if it were to be called
        # In this case, we expect it not to be called, or to handle malformed input.
        # If the agent were to parse the LLM response, we'd mock that too.
        # For this test, we assume the agent's internal parsing/handling is robust.
        
        code_to_scan = "invalid syntax here ==" # Example of potentially invalid code structure
        
        # Mock the LLM's response to simulate no vulnerabilities found or an empty response
        mock_llm_response = {"vulnerabilities": []}
        llm_client.chat.completions.create.return_value.choices[0].message.content = str(mock_llm_response)

        vulnerabilities = agent.detect_vulnerabilities(code_to_scan)
        
        # Assert that the LLM was called (as the agent might still attempt analysis)
        # and that the result is handled gracefully.
        llm_client.chat.completions.create.assert_called_once()
        
        # Assert that an empty list of vulnerabilities is returned, indicating graceful handling
        assert vulnerabilities == {"vulnerabilities": []}
import pytest
from unittest.mock import MagicMock

from agentverse.agents.security import SecurityAgent
from agentverse.message import Message, VulnerabilityReportMessage

class TestSecurityAgent:
    def test_security_agent_initialization(self):
        """Test that the SecurityAgent can be initialized correctly."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        assert agent.name == "SecurityAgent"
        assert agent.description == "Scans code for potential security vulnerabilities."
        assert agent.llm_client == llm_client

    def test_scan_hardcoded_secret(self):
        """Test that submitting code with a hard-coded secret detects hardcoded_secret and line number."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        code_to_scan = "API_KEY = 'secret123'\nprint('hello')"
        report = agent.scan_for_vulnerabilities(code_to_scan)
        
        # Depending on return type (dict or object or string), check for vulnerability info
        if isinstance(report, dict):
            vulns = report.get("vulnerabilities", [])
        else:
            vulns = getattr(report, "vulnerabilities", [])

        assert any(
            v.get("type") == "hardcoded_secret" and v.get("line") == 1
            if isinstance(v, dict) else getattr(v, "type", None) == "hardcoded_secret" and getattr(v, "line", None) == 1
            for v in vulns
        )

    def test_scan_clean_code(self):
        """Test that submitting clean code returns an empty vulnerabilities list."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        code_to_scan = "x = 1\ny = 2\nprint(x + y)"
        report = agent.scan_for_vulnerabilities(code_to_scan)
        
        if isinstance(report, dict):
            vulns = report.get("vulnerabilities", [])
        else:
            vulns = getattr(report, "vulnerabilities", [])

        assert len(vulns) == 0

    def test_vulnerability_report_message_emitted(self):
        """Test that the VulnerabilityReportMessage is correctly emitted when handling a message."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        
        # Mock send_message or verify message emission mechanism
        agent.send_message = MagicMock()
        
        message = Message(sender="TestSender", recipient="SecurityAgent", content={"code": "API_KEY = 'secret123'"})
        agent.handle_message(message)
        
        agent.send_message.assert_called_once()
        sent_message = agent.send_message.call_args[0][1] # Get the second argument of the call which is the message object
        assert isinstance(sent_message, VulnerabilityReportMessage)
        assert sent_message.content["vulnerability"]["type"] == "hardcoded_secret"
        assert sent_message.content["vulnerability"]["line"] == 1
        
    def test_report_vulnerability(self):
        """Test that report_vulnerability emits the correct message."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        agent.send_message = MagicMock()

        vulnerability_details = {
            "type": "sql_injection",
            "line": 10,
            "description": "Potential SQL injection vulnerability found.",
            "code_snippet": "SELECT * FROM users WHERE id = '" + "malicious_input" + "'"
        }
        affected_code = "code_line_1\ncode_line_2"

        agent.report_vulnerability(vulnerability_details, affected_code)

        agent.send_message.assert_called_once()
        sent_message = agent.send_message.call_args[0][1] # Get the second argument of the call which is the message object

        assert isinstance(sent_message, VulnerabilityReportMessage)
        assert sent_message.recipient == "ManagerAgent"
        assert sent_message.sender == "SecurityAgent"
        assert sent_message.content["vulnerability"] == vulnerability_details
        assert sent_message.content["affected_code"] == affected_code
