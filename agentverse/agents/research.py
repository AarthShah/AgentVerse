from agentverse.agents import Agent
from agentverse.message import Message, TechnologySuggestionMessage, ResultMessage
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

    def suggest_technology_stack(self, project_description: str) -> str:
        """Suggests a technology stack based on the project description."""
        domain = self._match_domain(project_description)
        if domain == "general":
            return "Python, Flask, SQLAlchemy, Docker"
        elif domain == "web":
            return "Python, Django, PostgreSQL, React, Docker"
        elif domain == "data_science":
            return "Python, Pandas, NumPy, Scikit-learn, TensorFlow, Docker"
        else:
            return "Python, general libraries, Docker"

    def process_inbox(self, message: Message) -> None:
        """Handles incoming messages, including technology suggestions."""
        if isinstance(message, TechnologySuggestionMessage):
            suggestions = self.suggest_technology_stack(message.content)
            # Assuming there's a way to send a reply, e.g., through a communication manager or by returning the message
            # For now, we'll print it as a simulation of sending a ResultMessage
            print(f"Sending ResultMessage to {message.sender}: {suggestions}")
            # In a real implementation, you would likely use a self.send_message(ResultMessage(sender=self.name, receiver=message.sender, content=suggestions))
        else:
            self.handle_message(message)


    def run(self, *args, **kwargs) -> None:
        """Placeholder run method for the initial workflow."""
        pass
