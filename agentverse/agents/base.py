from __future__ import annotations
from abc import ABC, abstractmethod
from typing import List, Any, Optional
from agentverse.message import Message
from agentverse.communication import CommunicationHub
from agentverse.llm import OpenAIAPIError
from agentverse.errors import AgentLogicError  # Import the new exception
import logging

logger = logging.getLogger(__name__)

class Agent(ABC):
    name: str
    description: str
    hub: CommunicationHub
    llm_client: Any

    def __init__(self, name: str, description: str, hub: CommunicationHub):
        self.name = name
        self.description = description
        self.hub = hub
        self.hub.register_agent(self)

    def send_message(self, recipient: 'Agent', message: Message) -> None:
        self.hub.send_message(recipient, message)

    def receive_message(self, message: Message) -> None:
        try:
            self.handle_message(message)
        except Exception as e:
            logger.exception(f"Unhandled exception while processing message from {message.sender}")
            # Wrap the exception in AgentLogicError and re-raise
            raise AgentLogicError(f"Error in agent logic for {self.name} when processing message from {message.sender}") from e

    @abstractmethod
    def handle_message(self, message: Message) -> None:
        pass

    @abstractmethod
    def process_message(self, message: Message) -> None:
        pass

    @abstractmethod
    def get_capabilities(self) -> List[str]:
        pass

    def generate_response(self, prompt: str) -> str | None:
        try:
            return self.llm_client.generate_response(prompt)
        except OpenAIAPIError as e:
            logger.warning(f"OpenAI API error: {e}")
            return None
