from typing import Callable, Dict, List, Optional, Any

TECH_STACK: Dict[str, List[str]] = {
    "web": ["flask", "fastapi", "django", "sqlalchemy", "gunicorn"],
    "ml": ["scikit-learn", "tensorflow", "pytorch", "pandas", "numpy"],
    "data": ["pandas", "numpy", "sqlalchemy", "alembic", "dask"],
    "testing": ["pytest", "tox", "coverage", "hypothesis"],
}


class AgentRegistry:
    """Manages and provides access to available agent types."""

    def __init__(self) -> None:
        self._agents: Dict[str, Any] = {}

    def register_agent(self, name: str, agent_cls: Any) -> None:
        """Register a new agent class or factory by name."""
        self._agents[name] = agent_cls

    def get_agent(self, name: str) -> Optional[Any]:
        """Retrieve an agent class or factory by name."""
        return self._agents.get(name)

    def list_agents(self) -> List[str]:
        """List all registered agent names."""
        return list(self._agents.keys())
