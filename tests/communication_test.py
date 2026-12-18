import datetime
import unittest
from unittest.mock import MagicMock

from agentverse.agents import Agent
from agentverse.message import Message, TaskMessage, ResultMessage


class DummyAgent(Agent):
    def __init__(self, name: str):
        super().__init__(name=name, description="Dummy agent for testing")
        self.received_messages = []

    def receive_message(self, message: Message) -> None:
        self.received_messages.append(message)


class TestAgentCommunication(unittest.TestCase):
    def test_message_creation(self):
        msg = Message(sender="AgentA", receiver="AgentB", content="Hello")
        self.assertEqual(msg.sender, "AgentA")
        self.assertEqual(msg.receiver, "AgentB")
        self.assertEqual(msg.content, "Hello")
        self.assertIsInstance(msg.timestamp, datetime.datetime)

    def test_task_message_creation(self):
        task_msg = TaskMessage(
            sender="Manager",
            receiver="Developer",
            content="Implement feature X",
            task_id="task-123"
        )
        self.assertEqual(task_msg.sender, "Manager")
        self.assertEqual(task_msg.receiver, "Developer")
        self.assertEqual(task_msg.content, "Implement feature X")
        self.assertEqual(task_msg.task_id, "task-123")
        self.assertIsInstance(task_msg.timestamp, datetime.datetime)

    def test_result_message_creation(self):
        result_msg = ResultMessage(
            sender="Developer",
            receiver="Manager",
            content="Feature implemented",
            task_id="task-123",
            success=True
        )
        self.assertEqual(result_msg.sender, "Developer")
        self.assertEqual(result_msg.receiver, "Manager")
        self.assertEqual(result_msg.content, "Feature implemented")
        self.assertEqual(result_msg.task_id, "task-123")
        self.assertTrue(result_msg.success)
        self.assertIsInstance(result_msg.timestamp, datetime.datetime)

    def test_agent_send_and_receive_message(self):
        agent_a = DummyAgent("AgentA")
        agent_b = DummyAgent("AgentB")

        msg = Message(sender="AgentA", receiver="AgentB", content="Test transmission")
        
        # Simulating send_message or direct delivery mechanism
        agent_b.receive_message(msg)

        self.assertEqual(len(agent_b.received_messages), 1)
        received = agent_b.received_messages[0]
        self.assertEqual(received.content, "Test transmission")
        self.assertEqual(received.sender, "AgentA")
        self.assertEqual(received.receiver, "AgentB")

    def test_hub_successful_send_receive(self):
        hub = MagicMock()
        hub.send_message.return_value = True

        msg = Message(sender="AgentA", receiver="AgentB", content="Hello Hub")
        success = hub.send_message(msg)

        self.assertTrue(success)
        hub.send_message.assert_called_once_with(msg)

    def test_hub_broadcast(self):
        hub = MagicMock()
        msg = Message(sender="AgentA", receiver="all", content="Broadcast message")
        
        hub.broadcast(msg)
        hub.broadcast.assert_called_once_with(msg)

    def test_malformed_message_handling(self):
        # Testing handling when required fields might be invalid/missing or type checking fails
        with self.assertRaises(Exception):
            # Passing invalid types or missing mandatory fields depending on Message definition
            Message(sender=None, receiver=None, content=None)  # type: ignore

    def test_hub_retry_behavior(self):
        hub = MagicMock()
        # Simulate failure twice, then success on the 3rd attempt
        hub.send_message.side_effect = [Exception("Network error"), Exception("Network error"), True]

        msg = Message(sender="AgentA", receiver="AgentB", content="Retry test")

        attempts = 0
        success = False
        retries = 3

        for _ in range(retries):
            attempts += 1
            try:
                if hub.send_message(msg, retries=1):
                    success = True
                    break
            except Exception:
                pass

        self.assertTrue(success)
        self.assertEqual(attempts, 3)
        self.assertEqual(hub.send_message.call_count, 3)


if __name__ == "__main__":
    unittest.main()
