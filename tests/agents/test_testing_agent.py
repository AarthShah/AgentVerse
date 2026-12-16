import unittest
from unittest.mock import MagicMock

from agentverse.agents.testing import TestingAgent


class TestTestingAgent(unittest.TestCase):
    def test__init__(self):
        mock_llm_client = MagicMock()
        agent = TestingAgent(llm_client=mock_llm_client)

        self.assertEqual(agent.name, "TestingAgent")
        self.assertEqual(agent.description, "Generates test cases for code.")
        self.assertIs(agent.llm_client, mock_llm_client)
