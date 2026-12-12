"""Core application logic for AgentVerse."""
from agentverse.agents.manager import ManagerAgent
from agentverse.agents.research import ResearchAgent
from agentverse.agents.testing import TestingAgent
from agentverse.agents.security import SecurityAgent
from agentverse.message import TechnologySuggestionMessage, VulnerabilityReportMessage, BugReportMessage
from agentverse.config import OPENAI_API_KEY, OPENAI_MODEL_NAME
from agentverse.cli import create_project
