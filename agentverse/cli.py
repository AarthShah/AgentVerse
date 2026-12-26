import argparse
from typing import Any, List

from agentverse.agents.tech_registry import AgentRegistry
from agentverse.communication import CommunicationHub
from agentverse.project_initializer import ProjectInitializer


def create_project(project_name: str, requirements: List[str]) -> None:
    """Create a new AgentVerse project with initial requirements."""
    hub = CommunicationHub()
    try:
        initializer = ProjectInitializer(
            project_name=project_name,
            requirements=requirements,
            communication_hub=hub,
        )
        initializer.initialize()
        print(f"Project '{project_name}' successfully initialized.")
    finally:
        hub.shutdown()


def main() -> None:
    parser = argparse.ArgumentParser(description="Initialize a new AgentVerse project.")
    parser.add_argument("--name", required=True, help="Name of the project")
    parser.add_argument(
        "--requirements",
        required=True,
        help="Comma-separated list of project requirements",
    )

    args: argparse.Namespace = parser.parse_args()
    requirements_list: List[str] = [req.strip() for req in args.requirements.split(",") if req.strip()]
    create_project(project_name=args.name, requirements=requirements_list)


if __name__ == "__main__":
    main()


