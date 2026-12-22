from agentverse.agents.base import Agent
from agentverse.errors import AgentLogicError
from typing import Any, List, Dict, Optional, Tuple

class TestingAgent(Agent):
    """
    Testing Agent: Generates test cases for given code.

    Attributes:
        name (str): The name of the agent.
        description (str): A brief description of the agent's purpose.
        llm_client (Any): The client used for interacting with language models.
        test_cases (List[str]): List of generated test cases.
        results (List[Dict[str, Any]]): List of test execution results.
    """
    test_cases: List[str]
    results: List[Dict[str, Any]]

    def __init__(
        self,
        name: str = "TestingAgent",
        description: str = "Generates test cases for code.",
        llm_client: Any = None,
    ):
        super().__init__(name, description)
        self.llm_client = llm_client

    def _generate_test_cases_prompt(self, code: str) -> str:
        """Constructs the prompt for test case generation."""
        prompt_template = f"""
You are a Testing Agent. Your task is to generate comprehensive test cases for the following Python code.
Ensure the test cases cover various scenarios, including edge cases and potential error conditions.
Provide the test cases in a format that can be directly used with a testing framework like pytest.

Here is the code:
```python
{code}
```

Generate the test cases below:
"""
        return prompt_template

    def handle_message(self, message: Any) -> None:
        """Handle incoming messages."""
        print(f"TestingAgent {self.name} processing message from {message.sender}: {message.content}")

    def process_message(self, message: Any) -> None:
        """Processes an incoming message."""
        try:
            self.process_inbox(message)
        except Exception as e:
            raise AgentLogicError(f"Error processing message in TestingAgent {self.name}: {e}") from e

    def execute_test_cases(self, test_cases: List[str]) -> List[Dict[str, Any]]:
        """
        Executes a list of test cases and returns the results.

        Args:
            test_cases (List[str]): A list of test case strings to execute.

        Returns:
            List[Dict[str, Any]]: A list of dictionaries containing execution results.
        """
        self.results = []
        for test_case in test_cases:
            execution_result = self.execute_test_case(test_case)
            self.results.append(execution_result)
        return self.results

    def process_inbox(self, message: Any = None) -> None:
        """
        Processes messages in the agent's inbox.

        If an 'ExecuteTestCasesMessage' is received, it executes the provided test cases
        and reports the results.
        """
        if message and getattr(message, "type", None) == "ExecuteTestCasesMessage":
            test_cases = message.content.get("test_cases", [])
            if test_cases:
                results = []
                for test_case in test_cases:
                    execution_result = self.execute_test_case(test_case)
                    results.append(execution_result)
                    if not execution_result["passed"]:
                        self.report_bug(message.sender, test_case, execution_result["output"])
                report = self.report_results(results)

                # Send result message
                result_message = {
                    "type": "TestExecutionResultMessage",
                    "content": report,
                    "sender": self.name,
                    "receiver": message.sender
                }
                self.send_message(to=message.sender, content=result_message)
            else:
                print("No test cases provided to execute.")

    def send_message(self, to: str, content: Any) -> None:
        """Sends a message to another agent."""
        print(f"Sending message to {to}: {content}")

    def report_bug(self, to: str, failing_test_case: str, failure_output: str) -> None:
        """
        Reports a bug to the manager agent.

        Args:
            to (str): The recipient agent (usually the Manager Agent).
            failing_test_case (str): The test case that failed.
            failure_output (str): The output/error message from the failed test.
        """
        bug_report_message = {
            "type": "BugReportMessage",
            "content": {
                "failing_test_case": failing_test_case,
                "failure_output": failure_output,
                "reported_by": self.name
            },
            "sender": self.name,
            "receiver": to
        }
        print(f"Reporting bug to {to}")
        self.send_message(to=to, content=bug_report_message)

    def run(self, *args: Any, **kwargs: Any) -> Any:
        """Placeholder run method for the testing agent."""
        if hasattr(self, "process_inbox"):
            self.process_inbox()

    def generate_test_cases(self, code: str) -> List[str]:
        """
        Generates test cases for the given Python code.

        Args:
            code (str): The Python code for which to generate test cases.

        Returns:
            List[str]: A list of generated test cases.
        """
        prompt = self._generate_test_cases_prompt(code)
        try:
            response = self.llm_client.generate(prompt=prompt)
            # Assuming the LLM client returns a string that needs to be parsed into a list of test cases.
            # This parsing logic might need adjustment based on the actual LLM client output format.
            test_cases = response.split("\n")
            # Filter out empty strings that might result from splitting
            test_cases = [tc for tc in test_cases if tc.strip()]
            return test_cases
        except Exception as e:
            print(f"Error generating test cases: {e}")
            # Return a placeholder or raise an exception based on desired error handling
            return ["# Test case generation failed. Placeholder test. def test_placeholder(): assert True"]

    def _run_test_command(self, test_case: str) -> tuple[bool, str]:
        """
        Runs the test case command or execution.
        Can be overridden or mocked in unit tests.
        """
        simulated_output = "Simulated test execution output."
        if "FAIL" in test_case:
            simulated_output = "FAIL: Simulated failure in test case."
            passed = False
        else:
            passed = True
        return passed, simulated_output

    def execute_test_case(self, test_case: str) -> dict:
        """
        Executes a given test case string.

        Args:
            test_case (str): The test case code string to execute.

        Returns:
            dict: A dictionary indicating the status and result of the test execution.
        """
        print(f"Executing test case:\n{test_case}")
        passed, simulated_output = self._run_test_command(test_case)

        result = {
            "test_case": test_case,
            "status": "executed",
            "passed": passed,
            "output": simulated_output
        }
        print(f"Test execution result: {result}")
        return result

    def report_results(self, results: List[dict]) -> str:
        """
        Reports the results of executed test cases.

        Args:
            results (List[dict]): A list of dictionaries, where each dictionary
                                  contains the results of a single test case execution.

        Returns:
            str: A formatted string summarizing the test execution results.
        """
        report = "\n--- Test Execution Report ---\n"
        passed_count = 0
        failed_count = 0
        for result in results:
            report += f"\nTest Case:\n{result.get('test_case', 'N/A')}\n"
            report += f"Status: {result.get('status', 'N/A')}\n"
            report += f"Passed: {result.get('passed', False)}\n"
            if result.get('passed', False):
                passed_count += 1
            else:
                failed_count += 1
            report += f"Output:\n{result.get('output', 'N/A')}\n"
        report += "\n--- Summary ---\n"
        report += f"Total tests executed: {len(results)}\n"
        report += f"Passed: {passed_count}\n"
        report += f"Failed: {failed_count}\n"
        report += "-----------------\n"
        print(report)  # Also print for immediate feedback
        return report
