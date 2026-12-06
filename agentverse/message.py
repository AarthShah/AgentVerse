from typing import List, Any

class Message:
    def __init__(self, sender: str, content: Any):
        self.sender = sender
        self.content = content

class TaskMessage(Message):
    def __init__(self, sender: str, task_id: str, content: Any):
        super().__init__(sender, content)
        self.task_id = task_id

class ResultMessage(Message):
    def __init__(self, sender: str, task_id: str, result: Any):
        super().__init__(sender, result)
        self.task_id = task_id
        self.result = result

class TechnologySuggestionMessage(TaskMessage):
    def __init__(self, sender: str, task_id: str, project_description: str, technologies: List[str] = None):
        super().__init__(sender, task_id, project_description)
        self.project_description = project_description
        self.technologies = technologies or []

class ExecuteTestCasesMessage(TaskMessage):
    def __init__(self, sender: str, task_id: str, test_cases: List[Any]):
        super().__init__(sender, task_id, test_cases)
        self.test_cases = test_cases

class TestExecutionResultMessage(TaskMessage):
    def __init__(
        self,
        sender: str,
        task_id: str,
        success_count: int,
        failure_count: int,
        detailed_reports: Any,
    ):
        super().__init__(sender, task_id, detailed_reports)
        self.success_count = success_count
        self.failure_count = failure_count
        self.detailed_reports = detailed_reports
from typing import Dict

class VulnerabilityReportMessage(Message):
    """Message containing a vulnerability report."""

    type = "vulnerability_report"

    def __init__(self, sender: str, report: Dict[str, Any]):
        super().__init__(sender, report)
        self.report = report

class BugReportMessage(Message):
    """Message containing a bug report."""

    type = "bug_report"

    def __init__(self, sender: str, bug_description: str, affected_code: str, failed_test_case: Any):
        super().__init__(sender, bug_description)
        self.bug_description = bug_description
        self.affected_code = affected_code
        self.failed_test_case = failed_test_case
