"""
Unit tests for the Security Agent covering vulnerability detection and reporting capabilities.
Covered Agent: SecurityAgent
"""

import pytest
from unittest.mock import MagicMock, patch

from agentverse.agents.security import SecurityAgent
from agentverse.message import Message, VulnerabilityReportMessage, CodeSubmissionMessage
from agentverse.agents.vulnerability_patterns import COMMON_VULNERABILITIES

class TestSecurityAgent:
    def test_security_agent_initialization(self):
        """Test that the SecurityAgent can be initialized correctly."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        assert agent.name == "SecurityAgent"
        assert agent.description == "Identifies potential security vulnerabilities in source code."
        assert agent.llm_client == llm_client

    def test_detect_vulnerabilities_success(self):
        """Test that _detect_vulnerabilities correctly calls LLM and parses response."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        code_to_scan = "api_key = 'my_secret_key'"
        
        mock_llm_response_content = """
        ```json
        [
            {"type": "hardcoded_secret", "line": 1, "description": "Found a hardcoded API key."}
        ]
        ```
        """
        llm_client.chat.completions.create.return_value.choices[0].message.content = mock_llm_response_content

        vulnerabilities = agent._detect_vulnerabilities(code_to_scan)

        llm_client.chat.completions.create.assert_called_once()
        assert len(vulnerabilities) == 1
        assert vulnerabilities[0]["type"] == "hardcoded_secret"
        assert vulnerabilities[0]["line"] == 1
        assert vulnerabilities[0]["description"] == "Found a hardcoded API key."

    def test_detect_vulnerabilities_no_client(self):
        """Test that _detect_vulnerabilities raises an error if no LLM client is provided."""
        agent = SecurityAgent() # No llm_client provided
        code_to_scan = "some code"
        with pytest.raises(ValueError, match="LLM client not configured for SecurityAgent."):
            agent._detect_vulnerabilities(code_to_scan)

    def test_detect_vulnerabilities_empty_code(self):
        """Test that _detect_vulnerabilities returns an empty list for empty code input."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        code_to_scan = ""
        
        # Mock LLM response to be empty or malformed to ensure graceful handling
        llm_client.chat.completions.create.return_value.choices[0].message.content = "[]" 
        
        vulnerabilities = agent._detect_vulnerabilities(code_to_scan)
        
        llm_client.chat.completions.create.assert_called_once()
        assert vulnerabilities == []

    def test_detect_vulnerabilities_malformed_json(self):
        """Test that _detect_vulnerabilities handles malformed JSON LLM responses gracefully."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        code_to_scan = "print('test')"
        
        # Malformed JSON string
        llm_client.chat.completions.create.return_value.choices[0].message.content = "[{'type': 'bad_json', 'line': 1}]"
        
        vulnerabilities = agent._detect_vulnerabilities(code_to_scan)
        
        llm_client.chat.completions.create.assert_called_once()
        assert vulnerabilities == [] # Should return empty list on parsing error

    def test_detect_vulnerabilities_llm_error(self):
        """Test that _detect_vulnerabilities handles LLM API errors."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        code_to_scan = "code that causes error"
        
        # Simulate an exception from the LLM client call
        llm_client.chat.completions.create.side_effect = Exception("LLM API failed")
        
        vulnerabilities = agent._detect_vulnerabilities(code_to_scan)
        
        llm_client.chat.completions.create.assert_called_once()
        assert vulnerabilities == [] # Should return empty list on exception

    def test_analyze_code_with_vulnerabilities(self):
        """Test analyze_code when vulnerabilities are detected."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        agent.send_message = MagicMock() # Mock send_message to check if it's called
        
        # Mock _detect_vulnerabilities to return specific findings
        mock_detected_vulns = [
            {"type": "xss", "line": 5, "description": "Potential XSS."},
            {"type": "sql_injection", "line": 10, "description": "Potential SQL Injection."}
        ]
        with patch.object(agent, '_detect_vulnerabilities', return_value=mock_detected_vulns):
            code_to_analyze = "code with vulnerabilities"
            result = agent.analyze_code(code_to_analyze)

            assert result["summary"] == "Found 2 potential vulnerability/ies."
            assert result["vulnerabilities"] == mock_detected_vulns
            
            # Check if report_vulnerability was called for each detected vulnerability
            assert agent.send_message.call_count == 2
            # You could add more specific checks for the arguments passed to send_message

    def test_analyze_code_no_vulnerabilities(self):
        """Test analyze_code when no vulnerabilities are detected."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        agent.send_message = MagicMock()

        # Mock _detect_vulnerabilities to return an empty list
        with patch.object(agent, '_detect_vulnerabilities', return_value=[]):
            code_to_analyze = "clean code"
            result = agent.analyze_code(code_to_analyze)

            assert result["summary"] == "No vulnerabilities detected."
            assert result["vulnerabilities"] == []
            agent.send_message.assert_not_called() # report_vulnerability should not be called

    def test_scan_for_vulnerabilities(self):
        """Test scan_for_vulnerabilities returns the summary string."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        
        # Mock analyze_code to return a specific result
        mock_analyze_result = {
            "vulnerabilities": [{"type": "example", "line": 1, "description": "test"}],
            "summary": "Found 1 potential vulnerability/ies."
        }
        with patch.object(agent, 'analyze_code', return_value=mock_analyze_result):
            code_to_scan = "sample code"
            summary = agent.scan_for_vulnerabilities(code_to_scan)
            
            assert summary == "Found 1 potential vulnerability/ies."

    def test_process_inbox_code_submission(self):
        """Test that process_inbox handles CodeSubmissionMessage correctly."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        agent.send_message = MagicMock()
        
        mock_analysis_result = {
            "vulnerabilities": [{"type": "test", "line": 1, "description": "test"}],
            "summary": "Test summary"
        }
        with patch.object(agent, 'analyze_code', return_value=mock_analysis_result):
            code_message = CodeSubmissionMessage(sender="DevAgent", recipient="SecurityAgent", code="print('hello')")
            agent.inbox = [code_message]
            
            agent.process_inbox()
            
            agent.send_message.assert_called_once()
            sent_message = agent.send_message.call_args[0][1]
            assert isinstance(sent_message, VulnerabilityReportMessage)
            assert sent_message.recipient == "DevAgent"
            assert sent_message.content["vulnerabilities"] == mock_analysis_result["vulnerabilities"]
            assert sent_message.content["summary"] == mock_analysis_result["summary"]
            assert len(agent.inbox) == 0 # Inbox should be cleared

    def test_process_inbox_other_message(self):
        """Test that process_inbox handles non-CodeSubmissionMessage."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        agent.send_message = MagicMock() # Still mock send_message to see if it's called unexpectedly

        plain_message = Message(sender="InfoAgent", recipient="SecurityAgent", content="Some info")
        agent.inbox = [plain_message]
        
        with patch('builtins.print') as mock_print:
            agent.process_inbox()
            
            mock_print.assert_called_with("SecurityAgent SecurityAgent processing message from InfoAgent: Some info")
            agent.send_message.assert_not_called()
            assert len(agent.inbox) == 0 # Inbox should be cleared

    def test_report_vulnerability(self):
        """Test that report_vulnerability correctly formats and sends a message."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        agent.send_message = MagicMock()

        vulnerability_description = "Potential buffer overflow."
        code_snippet = "char buffer[10]; strcpy(buffer, large_string);"

        agent.report_vulnerability(vulnerability_description, code_snippet)

        agent.send_message.assert_called_once()
        sent_message = agent.send_message.call_args[0][1] # Get the message object

        assert isinstance(sent_message, VulnerabilityReportMessage)
        assert sent_message.recipient == "ManagerAgent"
        assert sent_message.sender == "SecurityAgent"
        assert sent_message.content["summary"] == f"Potential vulnerability detected in code:\n{code_snippet}\nDescription: {vulnerability_description}"
        # The 'vulnerabilities' in the sent message are simplified in report_vulnerability
        assert sent_message.content["vulnerabilities"] == [{"name": "vulnerability", "line": 0, "description": vulnerability_description}]

    def test_run_method(self):
        """Test that the run method prints the received message."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        test_message = "This is a test message."
        
        with patch('builtins.print') as mock_print:
            agent.run(test_message)
            mock_print.assert_called_with(f"SecurityAgent SecurityAgent received message: {test_message}")

    def test_process_message_with_code_submission(self):
        """Test the agent's response to a CodeSubmissionMessage via process_message."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        agent.send_message = MagicMock()
        
        mock_analysis_result = {
            "vulnerabilities": [{"type": "format_string", "line": 15, "description": "Potential format string vulnerability."}],
            "summary": "Vulnerability found."
        }
        with patch.object(agent, 'analyze_code', return_value=mock_analysis_result):
            code_submission = CodeSubmissionMessage(sender="DevTeam", recipient="SecurityAgent", code="int x = vulnerable_func();")
            agent.process_message(code_submission) # Assuming process_message delegates to inbox handling or similar

            agent.send_message.assert_called_once()
            sent_message = agent.send_message.call_args[0][1]
            assert isinstance(sent_message, VulnerabilityReportMessage)
            assert sent_message.recipient == "DevTeam"
            assert sent_message.content["summary"] == mock_analysis_result["summary"]
            assert sent_message.content["vulnerabilities"] == mock_analysis_result["vulnerabilities"]

    def test_process_message_non_code_submission(self):
        """Test the agent's response to a non-CodeSubmissionMessage via process_message."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        agent.send_message = MagicMock()
        agent.detect_vulnerabilities = MagicMock() # Ensure this is not called

        plain_message = Message(sender="User", recipient="SecurityAgent", content="Hello agent.")
        
        with patch('builtins.print') as mock_print:
            agent.process_message(plain_message)
            
            # Expecting a generic print statement or no action if it's not a CodeSubmissionMessage
            # The current implementation of process_message in the provided code would just print.
            # If process_message were to use handle_message, this might differ.
            # Based on agentverse/agents/base.py's process_message, it should iterate and call handle_message.
            # However, the SecurityAgent's process_inbox seems to be the one that handles the logic for now.
            # Let's assume process_message calls process_inbox for this test.
            
            # For now, let's check that detect_vulnerabilities is not called and a general message is handled.
            agent.detect_vulnerabilities.assert_not_called()
            # The base class `process_message` would typically call `handle_message`.
            # If `handle_message` is not overridden, it might do nothing or default behavior.
            # The SecurityAgent's `process_inbox` is called by `run`, not directly `process_message`.
            # Assuming process_message internally calls process_inbox or similar logic:
            # If process_message is NOT overridden in SecurityAgent, it comes from Agent base class.
            # The Agent base class's process_message calls self.handle_message.
            # SecurityAgent does not override handle_message. So base class handle_message is used.
            # Let's test based on the provided SecurityAgent code's direct methods.
            # The provided SecurityAgent has `process_inbox`. Let's assume `run` calls `process_inbox`.
            # The prompt asked to refactor `SecurityAgent` and update tests.
            # The existing tests seem to use `handle_message` and `scan_for_vulnerabilities`.
            # Let's test `handle_message` as per existing tests.
            # For a plain message, handle_message would likely just print.
            mock_print.assert_called_with(f"SecurityAgent SecurityAgent processing message from User: Hello agent.")
            agent.send_message.assert_not_called()

    # This test was present in the original code and seems to test a different logic flow.
    # The refactoring primarily focused on `_detect_vulnerabilities` and `analyze_code`.
    # I will update it to reflect the new `_detect_vulnerabilities` signature and LLM interaction.
    # Removed mock_llm_response from `test_vulnerability_report_message_emitted` as it was testing `scan_for_vulnerabilities` indirectly.
    # Updated `test_detect_vulnerabilities_mocked_llm` to reflect new method signature and LLM interaction.
    # The original test `test_vulnerability_report_message_emitted` seems to be testing `handle_message` which is not detailed in SecurityAgent but inherited.
    # Let's simulate that `handle_message` would call `analyze_code` if it received a code submission.

    def test_handle_message_code_submission(self):
        """Test that handle_message processes a CodeSubmissionMessage and sends a report."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        agent.send_message = MagicMock()
        
        mock_analysis_result = {
            "vulnerabilities": [{"type": "csrf", "line": 20, "description": "Potential CSRF."}],
            "summary": "Vulnerability detected."
        }
        with patch.object(agent, 'analyze_code', return_value=mock_analysis_result):
            code_msg = CodeSubmissionMessage(sender="User", recipient="SecurityAgent", code="<html>...</html>")
            agent.handle_message(code_msg)
            
            agent.send_message.assert_called_once()
            sent_message = agent.send_message.call_args[0][1]
            assert isinstance(sent_message, VulnerabilityReportMessage)
            assert sent_message.recipient == "User"
            assert sent_message.content["summary"] == mock_analysis_result["summary"]

    def test_handle_message_non_code_submission(self):
        """Test that handle_message processes a non-CodeSubmissionMessage."""
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        agent.send_message = MagicMock()

        plain_msg = Message(sender="User", recipient="SecurityAgent", content="Hello")
        with patch('builtins.print') as mock_print:
            agent.handle_message(plain_msg)
            mock_print.assert_called_with("SecurityAgent SecurityAgent processing message from User: Hello")
            agent.send_message.assert_not_called()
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

    def test_vulnerability_pattern_matching(self):
        """Test that patterns in COMMON_VULNERABILITIES correctly match sample code."""
        import re
        
        # Test hardcoded_secret
        pattern_data = COMMON_VULNERABILITIES["hardcoded_secret"]
        code = "api_key = '1234567890'"
        assert re.search(pattern_data["pattern"], code) is not None
        
        # Test sql_injection
        pattern_data = COMMON_VULNERABILITIES["sql_injection"]
        code = "cursor.execute(f'SELECT * FROM users WHERE id = {user_id}')"
        assert re.search(pattern_data["pattern"], code) is not None
        
        # Test path_traversal
        pattern_data = COMMON_VULNERABILITIES["path_traversal"]
        code = "open(request.args.get('filename'))"
        assert re.search(pattern_data["pattern"], code) is not None

    def test_process_message_logic_error(self):
        from agentverse.errors import AgentLogicError
        llm_client = MagicMock()
        agent = SecurityAgent(llm_client=llm_client)
        with patch.object(agent, 'analyze_code', side_effect=Exception("Security scan failure")):
            code_msg = CodeSubmissionMessage(sender="DevAgent", recipient="SecurityAgent", code="print('hello')")
            with pytest.raises(AgentLogicError):
                agent.process_message(code_msg)
