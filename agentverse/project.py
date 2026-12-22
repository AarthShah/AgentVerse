import os
import shutil
from pathlib import Path
from typing import List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from agentverse.agents.base import Agent
    from agentverse.communication import CommunicationHub


class ProjectInitializer:
    """Initializes a new AgentVerse project with initial requirements and configuration."""

    project_name: str
    requirements: str
    project_dir: Path
    agents: List["Agent"]
    hub: Optional["CommunicationHub"]

    def __init__(self, project_name: str, requirements: str) -> None:
        """Initialize the ProjectInitializer with a project name and requirements."""
        self.project_name = project_name
        self.requirements = requirements
        self.project_dir = Path("./projects") / self.project_name
        self.agents = []
        self.hub = None

    def initialize(self) -> None:
        """Create the project directory, README, environment file, and requirements file."""
        if self.project_dir.exists():
            raise FileExistsError(f"Project directory already exists: {self.project_dir}")

        self.project_dir.mkdir(parents=True, and_parents=False)  # type: ignore[call-arg]
        # Using pathlib parents=True is sufficient
        self.project_dir.mkdir(parents=True, exist_ok=False)

        readme_path = self.project_dir / "README.md"
        readme_content = f"# {self.project_name}\n\n## Requirements\n{self.requirements}\n"
        readme_path.write_text(readme_content, encoding="utf-8")

        env_example_path = Path(".env.example")
        if env_example_path.exists():
            shutil.copy(env_example_path, self.project_dir / ".env")
        else:
            (self.project_dir / ".env").write_text("OPENAI_API_KEY=your_openai_api_key_here\n", encoding="utf-8")

        requirements_path = self.project_dir / "requirements.txt"
        requirements_path.write_text("", encoding="utf-8")
