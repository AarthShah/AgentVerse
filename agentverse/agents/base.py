from abc import ABC, abstractmethod
from typing import List, Any
from agentverse.message import Message
from agentverse.communication import CommunicationHub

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
