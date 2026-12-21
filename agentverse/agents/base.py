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
        try:
            self.handle_message(message)
        except Exception as e:
            logger.exception(f"Unhandled exception while processing message from {message.sender}")
            # Send a generic failure message back to the sender
            failure_msg = Message(sender=self.name, content=f"Error processing your message: {e}")
            # Attempt to route the failure message back to the original sender
            try:
                self.hub.send_message(message.sender, failure_msg)  # type: ignore[arg-type]
            except Exception:
                # If routing fails, just log the secondary error
                logger.exception("Failed to send failure message back to sender")

    @abstractmethod
    def handle_message(self, message: Message) -> None:
        pass

    def generate_response(self, prompt: str) -> str | None:
        try:
            return self.llm_client.generate_response(prompt)
        except OpenAIAPIError as e:
            logger.warning(f"OpenAI API error: {e}")
            return None
