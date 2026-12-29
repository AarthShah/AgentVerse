from agentverse.agents.base import Agent
from agentverse.errors import AgentLogicError
from agentverse.message import Message
from typing import Any, List, Dict, Optional, Tuple

from langchain_core.runnables import RunnableConfig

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
        super().__init__(name, description, llm_client=llm_client)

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

    def invoke(self, input: Any, config: Optional[RunnableConfig] = None, **kwargs: Any) -> Any:
        """LangChain Runnable interface invoke method."""
        return self.process_message(input, config=config, **kwargs)

    async def ainvoke(self, input: Any, config: Optional[RunnableConfig] = None, **kwargs: Any) -> Any:
        """LangChain Runnable interface ainvoke method."""
        return self.invoke(input, config=config, **kwargs)

    def process_message(self, message: Message, config: Optional[RunnableConfig] = None, **kwargs: Any) -> None:
        """Processes an incoming message."""
        try:
            # Ensure inbox exists before appending
            if not hasattr(self, "inbox") or self.inbox is None:
                self.inbox = []
            self.inbox.append(message)
            self.process_inbox()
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

    def process_inbox(self, message: Optional[Message] = None) -> None:
        """
        Processes messages in the agent's inbox.

        If an 'ExecuteTestCasesMessage' is received, it executes the provided test cases
        and reports the results.
        """
        if message and getattr(message, "message_type", None) == "ExecuteTestCasesMessage":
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
                result_message = Message(
                    sender=self.name,
                    recipient=message.sender,
                    content=report,
                    message_type="TestExecutionResultMessage"
                )
                self.send_message(result_message)
            else:
                print("No test cases provided to execute.")
        elif message:
             print(f"TestingAgent {self.name} received message from {message.sender}: {message.content}")

        # Clear the inbox after processing if it exists
        if hasattr(self, "inbox") and self.inbox:
            self.inbox.clear()


    def send_message(self, message: Message) -> None:
        """Sends a message to another agent."""
        # In a real scenario, this would involve using a communication hub or similar mechanism.
        # For this refactoring, we'll simulate sending by printing.
        print(f"Sending message from {message.sender} to {message.recipient}: {message.content} (Type: {message.message_type})")

    def report_bug(self, to: str, failing_test_case: str, failure_output: str) -> None:
        """
        Reports a bug to the manager agent.

        Args:
            to (str): The recipient agent (usually the Manager Agent).
            failing_test_case (str): The test case that failed.
            failure_output (str): The output/error message from the failed test.
        """
        bug_report_message = Message(
            sender=self.name,
            recipient=to,
            content={
                "failing_test_case": failing_test_case,
                "failure_output": failure_output,
                "reported_by": self.name
            },
            message_type="BugReportMessage"
        )
        print(f"Reporting bug to {to}")
        self.send_message(bug_report_message)

    def run(self, *args: Any, **kwargs: Any) -> Any:
        """Placeholder run method for the testing agent."""
        self._logger.info(f"TestingAgent {self.name} starting run with args: {args}, kwargs: {kwargs}")
        # Typically, the run method would start a loop or process initial tasks.
        # For this refactoring, we assume process_message is called externally.
        pass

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
            # Assuming llm_client has a generate method that returns a string
            response = self.llm_client.generate(prompt=prompt)
            # Parse the response into a list of test cases. This parsing logic
            # may need adjustment based on the actual LLM client output format.
            test_cases = response.strip().split('\n')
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
        # This is a placeholder for actual test execution.
        # In a real system, this would execute the code and capture results.
        simulated_output = "Simulated test execution output."
        if "FAIL" in test_case or "assert False" in test_case:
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
