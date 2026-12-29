import re
from typing import Optional, Any, List, Dict, Union

from agentverse.agents import Agent
from agentverse.errors import AgentLogicError
from agentverse.message import Message, CodeSubmissionMessage, VulnerabilityReportMessage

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
        super().__init__(name, description, llm_client=llm_client)

    def process_message(self, message: Message) -> Any:
        """Processes an incoming message.

        Args:
            message (Message): The message to process.

        Returns:
            Any: The result of the message processing.
        """
        if isinstance(message, CodeSubmissionMessage):
            analysis_result = self.analyze_code(message.code)
            report_message = VulnerabilityReportMessage(
                sender=self.name,
                recipient=message.sender,
                vulnerabilities=analysis_result["vulnerabilities"],
                summary=analysis_result["summary"],
            )
            return self.send_message(message.sender, report_message)
        else:
            print(f"SecurityAgent {self.name} received unhandled message type: {type(message)}")
            return None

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


    def invoke(self, message: Message, config: Optional[Any] = None, **kwargs: Any) -> Any:
        """Invokes the agent with a message using the LangChain Runnable interface.

        Args:
            message (Message): The message to process.
            config (Optional[Any]): Configuration for the invocation.
            **kwargs: Additional keyword arguments.

        Returns:
            Any: The result of the message processing.
        """
        print(f"SecurityAgent {self.name} received message: {message}")
        return self.process_message(message)

    def run(self, message: Message) -> Any:
        """Receives and processes incoming messages or tasks.

        Args:
            message (Message): The message to process.

        Returns:
            Any: The result of the message processing.
        """
        self._logger.info(f"SecurityAgent {self.name} starting run with message: {message}")
        return self.invoke(message)


    def _detect_vulnerabilities(self, code: str, llm_client: Optional[Any] = None) -> List[Dict[str, Union[str, int]]]:
        """Detects common security vulnerabilities in the provided code snippet using the LLM.

        Args:
            code (str): The source code string to be scanned.
            llm_client (Optional[Any]): Optional LLM client override.

        Returns:
            List[Dict[str, Any]]: A list of dictionaries, where each dictionary represents a
            detected vulnerability with 'type', 'line', and 'description'.
        """
        client = llm_client if llm_client is not None else self.llm_client
        if not client:
            raise ValueError("LLM client not configured for SecurityAgent.")

        prompt = f"""Analyze the following code for security vulnerabilities and return a JSON list of detected vulnerabilities.
Each vulnerability should be an object with 'type', 'line', and 'description'.
Example:
[
    {{"type": "hardcoded_secret", "line": 1, "description": "Found a hardcoded API key."}}
]

Code:
```python
{code}
```

Vulnerabilities (JSON):
"""
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",  # Or your preferred model
                messages=[
                    {"role": "system", "content": "You are a security expert analyzing code for vulnerabilities."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.0,
            )
            
            # Attempt to parse the response, expecting a JSON string
            vulnerabilities_str = response.choices[0].message.content.strip()
            # LLM might wrap JSON in markdown code blocks
            if vulnerabilities_str.startswith("```json"):
                vulnerabilities_str = vulnerabilities_str[7:-3].strip()
            elif vulnerabilities_str.startswith("```"):
                 vulnerabilities_str = vulnerabilities_str[3:-3].strip()

            import json
            detected = json.loads(vulnerabilities_str)

            # Ensure the output is a list of dictionaries with required keys
            if not isinstance(detected, list):
                return []

            valid_vulnerabilities = []
            for vuln in detected:
                if isinstance(vuln, dict) and all(k in vuln for k in ["type", "line", "description"]):
                    valid_vulnerabilities.append(vuln)
            
            return valid_vulnerabilities

        except Exception as e:
            print(f"Error analyzing code with LLM: {e}")
            return []


    def analyze_code(self, code: str) -> Dict[str, Any]:
        """Analyzes the provided source code for security vulnerabilities.

        Calls internal vulnerability detection and builds a structured report
        dictionary containing vulnerabilities and a summary.

        Args:
            code (str): The source code string to be analyzed.

        Returns:
            Dict[str, Any]: A report dictionary with keys 'vulnerabilities' 
            (list of dicts with 'type', 'line', and 'description') and 'summary' (human-readable string).
        """
        detected = self._detect_vulnerabilities(code)
        
        if detected:
            summary = f"Found {len(detected)} potential vulnerability/ies."
            for vuln in detected:
                # The report_vulnerability method expects a description and the code
                # We can format the vulnerability info into a description string
                self.report_vulnerability(
                    vulnerability_description=f"Vulnerability '{vuln['type']}' detected on line {vuln['line']}: {vuln['description']}",
                    code=code,
                )
        else:
            summary = "No vulnerabilities detected."

        return {
            "vulnerabilities": detected,
            "summary": summary,
        }

    def scan_for_vulnerabilities(self, code: str) -> str:
        """Performs a scan for common security issues in the provided code using LLM.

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
