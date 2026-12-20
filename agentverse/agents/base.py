from abc import ABC, abstractmethod
from typing import List, Any
from agentverse.message import Message
from agentverse.communication import CommunicationHub
from agentverse.llm import OpenAIAPIError
import logging

logger = logging.getLogger(__name__)

class Agent(ABC):
    def __init__(self, name: str, description: str, hub: CommunicationHub):
        self.name = name
        self.description = description
        self.hub = hub
        self.hub.register_agent(self)

    def send_message(self, recipient: 'Agent', message: Message) -> None:
        self.hub.send_message(recipient, message)

    def receive_message(self, message: Message) -> None:
        self.handle_message(message)

    @abstractmethod
    def handle_message(self, message: Message) -> None:
        pass

    def generate_response(self, prompt: str) -> str | None:
        try:
            return self.llm_client.generate_response(prompt)
        except OpenAIAPIError as e:
            logger.warning(f"OpenAI API error: {e}")
            return None
