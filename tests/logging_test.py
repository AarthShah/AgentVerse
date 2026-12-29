import logging
import pytest
from agentverse.message import Message
from tests.agents.base_test import ConcreteAgent


def test_agent_process_message_logging(caplog):
    agent = ConcreteAgent(name="TestAgent", description="A test agent.")
    message = Message(sender="User", content="Hello agent")

    with caplog.at_level(logging.INFO):
        agent.process_message(message)

    assert any("Hello agent" in record.message for record in caplog.records)
    assert any(record.levelname == "INFO" for record in caplog.records)


def test_agent_error_logging(caplog):
    agent = ConcreteAgent(name="TestAgent", description="A test agent.")

    with caplog.at_level(logging.ERROR):
        try:
            raise ValueError("Induced error")
        except ValueError as e:
            agent.logger.error(f"Error processing message: {e}")

    assert any("Induced error" in record.message for record in caplog.records)
    assert any(record.levelname == "ERROR" for record in caplog.records)
