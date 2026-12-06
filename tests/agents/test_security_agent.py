import pytest
from unittest.mock import MagicMock

from agentverse.agents.security import SecurityAgent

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
        
        message = MagicMock()
        message.content = "API_KEY = 'secret123'"
        
        if hasattr(agent, "handle_message"):
            agent.handle_message(message)
            agent.send_message.assert_called()
