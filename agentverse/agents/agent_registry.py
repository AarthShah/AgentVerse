from typing import Dict, Type, Any, List

class AgentRegistry:
    """
    Manages and provides access to available agent types.
    """
    def __init__(self):
        self._registry: Dict[str, Type[Any]] = {}

    def register_agent(self, agent_type: str, agent_class: Type[Any]) -> None:
        """
        Registers an agent class with a given type name.

        Args:
            agent_type: The unique name for the agent type (e.g., "developer", "researcher").
            agent_class: The agent class to register.
        """
        if agent_type in self._registry:
            raise ValueError(f"Agent type '{agent_type}' is already registered.")
        self._registry[agent_type] = agent_class

    def get_agent_class(self, agent_type: str) -> Type[Any]:
        """
        Retrieves the agent class for a given type name.

        Args:
            agent_type: The name of the agent type to retrieve.

        Returns:
            The agent class associated with the type name.

        Raises:
            KeyError: If the agent type is not found in the registry.
        """
        if agent_type not in self._registry:
            raise KeyError(f"Agent type '{agent_type}' not found in registry.")
        return self._registry[agent_type]

    def get_all_agent_types(self) -> List[str]:
        """
        Returns a list of all registered agent type names.
        """
        return list(self._registry.keys())

# Global instance of the AgentRegistry
agent_registry = AgentRegistry()
