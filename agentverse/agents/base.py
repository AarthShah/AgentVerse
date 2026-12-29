from __future__ import annotations
import logging
from abc import ABC, abstractmethod
from typing import List, Any, Optional

from langchain_core.runnables import Runnable
from agentverse.communication import CommunicationHub
from agentverse.errors import AgentLogicError
from agentverse.llm import OpenAIAPIError
from agentverse.logging import get_logger
from agentverse.message import Message

logger = logging.getLogger(__name__)


class Agent(ABC, Runnable):
    name: str
    description: str
    hub: CommunicationHub
    llm_client: Any
    lc_runnable: Runnable # Add LangChain runnable attribute

    def __init__(self, name: str, description: str, hub: CommunicationHub):
        self.name = name
        self.description = description
        self.hub = hub
        self._logger = get_logger(self.__class__.__name__)
        self.hub.register_agent(self)

    def send_message(self, recipient: 'Agent', message: Message) -> None:
        self.hub.send_message(recipient, message)

    def receive_message(self, message: Message) -> None:
        try:
            self._logger.info(f"Received message from {message.sender}: {message}")
            self.handle_message(message)
        except Exception as e:
            self._logger.error(f"Exception occurred while processing message from {message.sender}: {e}")
            logger.exception(f"Unhandled exception while processing message from {message.sender}")
            # Wrap the exception in AgentLogicError and re-raise
            raise AgentLogicError(f"Error in agent logic for {self.name} when processing message from {message.sender}") from e

    @abstractmethod
    def handle_message(self, message: Message) -> None:
        pass

    # Implement the abstract method from Runnable
    def invoke(self, input: Any, config: Optional[dict] = None) -> Any:
        """
        Invokes the agent's logic with the given input.
        This method is part of the LangChain Runnable interface.
        """
        if isinstance(input, Message):
            self.process_message(input)
            # Assuming process_message returns a response or updates internal state
            # For now, let's return None or a status, adjust as needed
            return None
        else:
            raise TypeError(f"Expected Message type, but got {type(input)}")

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
