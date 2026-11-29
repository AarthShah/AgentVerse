from agentverse.agents import Agent
from agentverse.message import Message
from agentverse.registries import TECH_STACK
from typing import List, Optional
import re

class ResearchAgent(Agent):
    """
    Research Agent: Analyzes project requirements and user stories.
    """
    def __init__(
        self,
        name: str,
        description: str,
        llm_client=None,
    ):
        super().__init__(name, description)
        self.llm_client = llm_client

    def _match_domain(self, description: str) -> str:
        """Extract a domain keyword from the project description using simple keyword matching."""
        desc_lower = description.lower()
        for domain in TECH_STACK.keys():
            if domain in desc_lower:
                return domain
        return "general"

    @property
    def capabilities(self) -> List[str]:
        """Return the list of capabilities supported by this agent."""
        return ["technology_suggestion"]

    def handle_message(self, message: Message) -> None:
        """Receive and acknowledge incoming messages."""
        print(f"ResearchAgent {self.name} received message from {message.sender}: {message.content}")

    def run(self, *args, **kwargs) -> None:
        """Placeholder run method for the initial workflow."""
        pass
