"""Core application logic for AgentVerse."""
from typing import Any

from agentverse.agents.manager import ManagerAgent
from agentverse.agents.research import ResearchAgent
from agentverse.agents.security import SecurityAgent
from agentverse.agents.testing import TestingAgent
from agentverse.cli import create_project
from agentverse.config import OPENAI_API_KEY, OPENAI_MODEL_NAME
from agentverse.message import BugReportMessage, TechnologySuggestionMessage, VulnerabilityReportMessage

OPENAI_API_KEY: str
OPENAI_MODEL_NAME: str
