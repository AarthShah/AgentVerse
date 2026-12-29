import datetime
import asyncio
import threading
import logging
from typing import Dict, Optional, Any, Union

from agentverse.logging_config import get_logger
from agentverse.errors import AgentLogicError

logger = get_logger('CommunicationHub')
from langchain_core.runnables import Runnable

class CommunicationError(Exception):
    """Custom exception raised for communication failures in CommunicationHub."""
    pass


class CommunicationHub:
    """
    Manages communication channels (asyncio.Queue) for agents in a thread-safe manner.
    """
    def __init__(self) -> None:
        self._queues: Dict[str, asyncio.Queue] = {}
        self._runnables: Dict[str, Runnable] = {}
        self._lock = threading.Lock()

    def register_agent(self, agent_name: str) -> asyncio.Queue:
        with self._lock:
            if agent_name not in self._queues:
                self._queues[agent_name] = asyncio.Queue()
            return self._queues[agent_name]

    def register_runnable_agent(self, agent_name: str, agent: Runnable) -> None:
        with self._lock:
            self._runnables[agent_name] = agent

    def unregister_agent(self, agent_name: str) -> None:
        with self._lock:
            if agent_name in self._queues:
                del self._queues[agent_name]
            if agent_name in self._runnables:
                del self._runnables[agent_name]

    def get_agent(self, agent_name: str) -> Optional[Union[asyncio.Queue, Runnable]]:
        with self._lock:
            if agent_name in self._runnables:
                return self._runnables[agent_name]
            return self._queues.get(agent_name)

    def get_queue(self, agent_name: str) -> asyncio.Queue:
        with self._lock:
            if agent_name not in self._queues:
                self._queues[agent_name] = asyncio.Queue()
            return self._queues[agent_name]

    async def send_message(self, message: 'Message', retries: int = 3, delay: float = 1.0, timeout: float = 5.0) -> None:
        """
        Sends a message to the recipient's queue with retry logic, timeout handling, and detailed logging.
        If the recipient is a LangChain Runnable agent, invokes it with the message.
        Raises CommunicationError on failure.
        """
        recipient = message.recipient.name if hasattr(message.recipient, 'name') else message.recipient
        
        # Check if recipient is a LangChain Runnable and execute it
        agent_instance = self.get_agent(recipient)
        if agent_instance is not None and isinstance(agent_instance, Runnable):
            last_exception = None
            for attempt in range(1, retries + 1):
                try:
                    logger.debug("Attempt %d/%d: Invoking Runnable agent %s from %s", attempt, retries, recipient, message.sender)
                    if hasattr(agent_instance, "ainvoke"):
                        await asyncio.wait_for(agent_instance.ainvoke(message), timeout=timeout)
                    else:
                        await asyncio.wait_for(asyncio.to_thread(agent_instance.invoke, message), timeout=timeout)
                    logger.info("Successfully invoked Runnable agent %s from %s", recipient, message.sender)
                    return
                except asyncio.TimeoutError as e:
                    last_exception = e
                    logger.warning("Timeout while invoking Runnable agent %s on attempt %d", recipient, attempt)
                except Exception as e:
                    last_exception = e
                    logger.warning("Error while invoking Runnable agent %s on attempt %d: %s", recipient, attempt, e)

                if attempt < retries:
                    await asyncio.sleep(delay)

            error_msg = f"Failed to invoke Runnable agent {recipient} after {retries} attempts. Last error: {last_exception}"
            logger.error(error_msg)
            raise CommunicationError(error_msg)

        queue = self.get_queue(recipient)

        last_exception = None
        for attempt in range(1, retries + 1):
            try:
                logger.debug("Attempt %d/%d: Sending message from %s to %s", attempt, retries, message.sender, recipient)
                await asyncio.wait_for(queue.put(message), timeout=timeout)
                logger.info("Successfully sent message from %s to %s", message.sender, recipient)
                return
            except asyncio.TimeoutError as e:
                last_exception = e
                logger.warning("Timeout while sending message from %s to %s on attempt %d", message.sender, recipient, attempt)
            except Exception as e:
                last_exception = e
                logger.warning("Error while sending message from %s to %s on attempt %d: %s", message.sender, recipient, attempt, e)

            if attempt < retries:
                await asyncio.sleep(delay)

        error_msg = f"Failed to send message from {message.sender} to {recipient} after {retries} attempts. Last error: {last_exception}"
        logger.error(error_msg)
        raise CommunicationError(error_msg)

    async def broadcast_message(self, message: 'Message', exclude_sender: bool = True, retries: int = 3, delay: float = 1.0, timeout: float = 5.0) -> None:
        """
        Broadcasts a message to all registered agents except optionally the sender.
        """
        sender_name = message.sender.name if hasattr(message.sender, 'name') else message.sender
        with self._lock:
            all_agents = set(self._queues.keys()) | set(self._runnables.keys())
            recipients = [agent_name for agent_name in all_agents if not (exclude_sender and agent_name == sender_name)]

        if not recipients:
            logger.info("No recipients available for broadcast from %s", sender_name)
            return

        tasks = []
        for recipient in recipients:
            # Create a message copy or send the same message object with recipient updated/targeted
            broadcast_msg = Message(sender=message.sender, recipient=recipient, content=message.content)
            # Preserve timestamp if needed or use original
            broadcast_msg.timestamp = message.timestamp
            tasks.append(self.send_message(broadcast_msg, retries=retries, delay=delay, timeout=timeout))

        results = await asyncio.gather(*tasks, return_exceptions=True)
        for recipient, res in zip(recipients, results):
            if isinstance(res, Exception):
                logger.error("Failed to broadcast message to %s: %s", recipient, res)

    async def receive_message(self, agent_name: str, timeout: Optional[float] = None) -> 'Message':
        """
        Receives a message from the agent's queue with optional timeout and detailed logging.
        Raises CommunicationError on failure or timeout.
        """
        agent_instance = self.get_agent(agent_name)
        if agent_instance is not None and isinstance(agent_instance, Runnable):
            error_msg = f"Agent {agent_name} is a LangChain Runnable and handles inputs via invocation chains rather than queue reception."
            logger.error(error_msg)
            raise CommunicationError(error_msg)

        queue = self.get_queue(agent_name)
        try:
            logger.debug("Agent %s waiting for message (timeout=%s)", agent_name, timeout)
            if timeout is not None:
                message = await asyncio.wait_for(queue.get(), timeout=timeout)
            else:
                message = await queue.get()
            logger.info("Agent %s successfully received message from %s", agent_name, message.sender)
            return message
        except asyncio.TimeoutError as e:
            error_msg = f"Timeout while receiving message for agent {agent_name}"
            logger.warning(error_msg)
            raise CommunicationError(error_msg) from e
        except AgentLogicError as e:
            error_msg = f"Agent logic error encountered by {agent_name}: {e}"
            logger.error(error_msg)
            # Notify the sender if possible
            try:
                if 'message' in locals() and message and message.sender:
                    sender_ref = message.sender.name if hasattr(message.sender, 'name') else message.sender
                    error_result = ResultMessage(
                        sender=agent_name,
                        recipient=sender_ref,
                        content=f"Logic error processing message: {e}",
                        result_data=str(e),
                        status="failure"
                    )
                    await self.send_message(error_result)
            except Exception as notify_err:
                logger.error("Failed to notify sender of agent logic error: %s", notify_err)
            raise CommunicationError(error_msg) from e
        except Exception as e:
            error_msg = f"Error while receiving message for agent {agent_name}: {e}"
            logger.error(error_msg)
            raise CommunicationError(error_msg) from e

class Message:
    """
    Represents a message exchanged between agents.

    Attributes:
        sender (str): The name of the agent sending the message.
        recipient (str): The name of the agent receiving the message.
        content (str): The content of the message.
        timestamp (datetime.datetime): The time at which the message was sent.
    """
    def __init__(self, sender: str, recipient: str, content: str):
        self.sender = sender
        self.recipient = recipient
        self.content = content
        self.timestamp = datetime.datetime.now()

    def __repr__(self) -> str:
        return f"Message(sender='{self.sender}', recipient='{self.recipient}', content='{self.content}', timestamp='{self.timestamp}')"

class TaskMessage(Message):
    """
    Represents a message with an assigned task.

    Attributes:
        sender (str): The name of the agent sending the message.
        recipient (str): The name of the agent receiving the message.
        content (str): The content of the message (usually task details).
        task_description (str): A detailed description of the task.
        due_date (datetime.date): The due date for the task.
    """
    def __init__(self, sender: str, recipient: str, content: str, task_description: str, due_date: datetime.date):
        super().__init__(sender, recipient, content)
        self.task_description = task_description
        self.due_date = due_date

    def __repr__(self) -> str:
        return f"TaskMessage(sender='{self.sender}', recipient='{self.recipient}', content='{self.content}', task_description='{self.task_description}', due_date='{self.due_date}', timestamp='{self.timestamp}')"

class ResultMessage(Message):
    """
    Represents a message conveying the result or status update of an operation.

    Attributes:
        sender (str): The name of the agent sending the message.
        recipient (str): The name of the agent receiving the message.
        content (str): The content of the message.
        result_data (Any): The data or payload resulting from the operation.
        status (str): The outcome status of the operation (e.g., 'success', 'failure').
    """
    def __init__(self, sender: str, recipient: str, content: str, result_data: any, status: str):
        super().__init__(sender, recipient, content)
        self.result_data = result_data
        self.status = status

    def __repr__(self) -> str:
        return f"ResultMessage(sender='{self.sender}', recipient='{self.recipient}', content='{self.content}', result_data='{self.result_data}', status='{self.status}', timestamp='{self.timestamp}')"
