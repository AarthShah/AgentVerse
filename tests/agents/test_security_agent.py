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
