from typing import Optional

class AgentLogicError(Exception):
    """Custom exception for errors occurring within agent logic."""
    def __init__(self, message: str = "") -> None:
        super().__init__(message)
