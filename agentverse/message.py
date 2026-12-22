from dataclasses import dataclass, field, asdict
from typing import List, Any, Dict, Optional

@dataclass
class Message:
    sender: str
    recipient: str = ""
    content: Any = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if not self.sender or not isinstance(self.sender, str):
            raise ValueError("sender must be a non-empty string")

    def __str__(self) -> str:
        return f"Message(sender={self.sender}, content={self.content})"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

@dataclass
class TaskMessage(Message):
    task_id: str

    def __post_init__(self):
        super().__post_init__()
        if not self.task_id or not isinstance(self.task_id, str):
            raise ValueError("task_id must be a non-empty string")

    def __str__(self) -> str:
        return f"TaskMessage(sender={self.sender}, task_id={self.task_id}, content={self.content})"

@dataclass
class ResultMessage(Message):
    task_id: str
    result: Any

    def __post_init__(self):
        super().__post_init__()
        if not self.task_id or not isinstance(self.task_id, str):
            raise ValueError("task_id must be a non-empty string")

    def __str__(self) -> str:
        return f"ResultMessage(sender={self.sender}, task_id={self.task_id}, result={self.result})"

@dataclass
class TechnologySuggestionMessage(TaskMessage):
    project_description: str
    technologies: List[str] = field(default_factory=list)

    def __post_init__(self):
        super().__post_init__()
        if not isinstance(self.technologies, list):
            raise ValueError("technologies must be a list")

    def __str__(self) -> str:
        return f"TechnologySuggestionMessage(sender={self.sender}, task_id={self.task_id}, project_description={self.project_description}, technologies={self.technologies})"

@dataclass
class ExecuteTestCasesMessage(TaskMessage):
    test_cases: List[Any] = field(default_factory=list)

    def __post_init__(self):
        super().__post_init__()
        if not isinstance(self.test_cases, list):
            raise ValueError("test_cases must be a list")

    def __str__(self) -> str:
        return f"ExecuteTestCasesMessage(sender={self.sender}, task_id={self.task_id}, test_cases={self.test_cases})"

@dataclass
class TestExecutionResultMessage(TaskMessage):
    success_count: int = 0
    failure_count: int = 0
    detailed_reports: Any = None

    def __post_init__(self):
        super().__post_init__()
        if not isinstance(self.success_count, int) or self.success_count < 0:
            raise ValueError("success_count must be a non-negative integer")
        if not isinstance(self.failure_count, int) or self.failure_count < 0:
            raise ValueError("failure_count must be a non-negative integer")

    def __str__(self) -> str:
        return f"TestExecutionResultMessage(sender={self.sender}, task_id={self.task_id}, success_count={self.success_count}, failure_count={self.failure_count}, detailed_reports={self.detailed_reports})"

@dataclass
class VulnerabilityReportMessage(Message):
    """Message containing a vulnerability report."""
    report: Dict[str, Any] = field(default_factory=dict)
    type: str = field(default="vulnerability_report", init=False)

    def __post_init__(self):
        super().__post_init__()
        if not isinstance(self.report, dict):
            raise ValueError("report must be a dictionary")

    def __str__(self) -> str:
        return f"VulnerabilityReportMessage(sender={self.sender}, type={self.type}, report={self.report})"

@dataclass
class BugReportMessage(Message):
    """Message containing a bug report."""
    bug_description: str = ""
    affected_code: str = ""
    failed_test_case: Any = None
    type: str = field(default="bug_report", init=False)

    def __post_init__(self):
        super().__post_init__()
        if not isinstance(self.bug_description, str):
            raise ValueError("bug_description must be a string")
        if not isinstance(self.affected_code, str):
            raise ValueError("affected_code must be a string")

    def __str__(self) -> str:
        return f"BugReportMessage(sender={self.sender}, type={self.type}, bug_description={self.bug_description}, affected_code={self.affected_code}, failed_test_case={self.failed_test_case})"
