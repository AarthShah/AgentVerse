import re
from typing import Optional, Any, List, Tuple, Dict

from agentverse.agents import Agent
from agentverse.task import Task
from agentverse.message import CodeSubmissionMessage, VulnerabilityReportMessage
from agentverse.utils.vulnerabilities import COMMON_VULNERABILITIES

class SecurityAgent(Agent):
    """Security Agent: Responsible for identifying potential security vulnerabilities.

    The SecurityAgent analyzes code implementations to detect common security flaws,
    vulnerabilities, and bad practices, leveraging LLM capabilities or static rules
    to ensure applications meet secure coding standards.

    Attributes:
        name (str): The name of the security agent.
        description (str): A detailed description of the agent's purpose and capabilities.
        llm_client (Any): The language model client used to process and analyze code.
    """

    def __init__(
        self,
        name: str = "SecurityAgent",
        description: str = "Identifies potential security vulnerabilities in source code.",
        llm_client: Optional[Any] = None,
    ):
        """Initializes the SecurityAgent with optional name, description, and LLM client.

        Args:
            name (str): The name assigned to the agent. Defaults to "SecurityAgent".
            description (str): The purpose description of the agent.
            llm_client (Optional[Any]): The client for LLM interaction. Defaults to None.
        """
        super().__init__(name, description, llm_client)

    def process_inbox(self) -> None:
        """Iterate through the agent's inbox, process messages, and clear the inbox."""
        if not hasattr(self, "inbox") or not self.inbox:
            return
        
        for message in self.inbox:
            if isinstance(message, CodeSubmissionMessage):
                analysis_result = self.analyze_code(message.code)
                report_message = VulnerabilityReportMessage(
                    sender=self.name,
                    recipient=message.sender,
                    vulnerabilities=analysis_result["vulnerabilities"],
                    summary=analysis_result["summary"],
                )
                self.send_message(message.sender, report_message)
            else:
                print(f"SecurityAgent {self.name} processing message from {message.sender}: {message.content}")
        
        self.inbox.clear()

    def report_vulnerability(self, vulnerability_description: str, code: str) -> None:
        """Reports a detected vulnerability to the manager agent.

        Args:
            vulnerability_description (str): A description of the vulnerability.
            code (str): The code snippet containing the vulnerability.
        """
        report_message = VulnerabilityReportMessage(
            sender=self.name,
            recipient="ManagerAgent",  # Assuming ManagerAgent is the recipient
            vulnerabilities=[{"name": "vulnerability", "line": 0, "description": vulnerability_description}], # Simplified for now
            summary=f"Potential vulnerability detected in code:\n{code}\nDescription: {vulnerability_description}",
        )
        self.send_message(report_message.recipient, report_message)


    def run(self, message: Any) -> None:
        """Receives and processes incoming messages or tasks."""
        print(f"SecurityAgent {self.name} received message: {message}")

    def _detect_vulnerabilities(self, code: str) -> List[Tuple[str, int]]:
        """Detects common security vulnerabilities in the provided code snippet.

        Args:
            code (str): The source code string to be scanned.

        Returns:
            List[Tuple[str, int]]: A list of tuples containing the vulnerability name
            and the line number of each occurrence.
        """
        results = []
        for vuln_name, pattern in COMMON_VULNERABILITIES.items():
            for match in re.finditer(pattern, code):
                line_number = code.count("\n", 0, match.start()) + 1
                results.append((vuln_name, line_number))
        return results

    def analyze_code(self, code: str) -> Dict[str, Any]:
        """Analyzes the provided source code for security vulnerabilities.

        Calls internal vulnerability detection and builds a structured report
        dictionary containing vulnerabilities and a summary.

        Args:
            code (str): The source code string to be analyzed.

        Returns:
            Dict[str, Any]: A report dictionary with keys 'vulnerabilities' 
            (list of dicts with 'name' and 'line') and 'summary' (human-readable string).
        """
        detected = self._detect_vulnerabilities(code)
        vulnerabilities = [{"name": vuln_name, "line": line} for vuln_name, line in detected]
        
        if vulnerabilities:
            summary = f"Found {len(vulnerabilities)} potential vulnerability/ies."
            for vuln in vulnerabilities:
                self.report_vulnerability(
                    vulnerability_description=f"Vulnerability '{vuln['name']}' detected on line {vuln['line']}.",
                    code=code,
                )
        else:
            summary = "No vulnerabilities detected."

        return {
            "vulnerabilities": vulnerabilities,
            "summary": summary,
        }

    def scan_for_vulnerabilities(self, code: str) -> str:
        """Performs a rudimentary scan for common security issues in the provided code.

        Analyzes the target source code snippet to find potential security risks,
        vulnerabilities, or insecure patterns.

        Args:
            code (str): The source code string to be scanned.

        Returns:
            str: A report detailing identified vulnerabilities or a status message
            indicating the scan outcome.
        """
        result = self.analyze_code(code)
        return result["summary"]
