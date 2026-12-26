"""Configuration for AgentVerse."""

import os
from typing import Dict, List, Any

# OpenAI API settings
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL_NAME: str = os.getenv("OPENAI_MODEL_NAME", "gpt-4")

# Default settings
DEFAULT_MAX_ITERATIONS: int = 10
DEFAULT_TEMPERATURE: float = 0.7

# Testing Agent settings
# TODO: Add specific configurations for the Testing Agent if needed in the future.

# Security Agent settings
security_agent_config: Dict[str, Any] = {
    "enabled": True,
    "scan_timeout": 30,
}

# Agent capabilities configuration for task assignment
AGENT_CAPABILITIES: Dict[str, List[str]] = {
    "research": ["research", "analysis", "requirements", "user story"],
    "developer": ["code", "implement", "develop", "programming", "bug fix"],
    "testing": ["test", "qa", "quality assurance", "unit test", "integration test"],
    "security": ["security", "vulnerability", "audit", "scan"],
}


def register_default_agents(registry: Any) -> None:
    """Register default agents with the given AgentRegistry."""
    from agentverse.agents.testing import TestingAgent
    from agentverse.llm import get_llm_client

    llm_client = get_llm_client()
    testing_agent = TestingAgent(llm_client=llm_client)
    registry.register_agent("testing", testing_agent)


def get_openai_api_key() -> str:
    """Retrieve the OpenAI API key, raising a ValueError if not set."""
    api_key = os.getenv("OPENAI_API_KEY", OPENAI_API_KEY)
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY environment variable is not set or is empty."
        )
    return api_key
