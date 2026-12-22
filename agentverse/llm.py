import openai
from openai import OpenAI
from typing import Any, Callable, TypeVar, List, Dict
from agentverse.config import get_openai_api_key, OPENAI_MODEL_NAME

T = TypeVar("T")


class OpenAIAPIError(Exception):
    """Custom exception for OpenAI API errors."""
    def __init__(self, message: str = "") -> None:
        super().__init__(message)


def _call_openai_api(func: Callable[..., T], *args: Any, **kwargs: Any) -> T:
    """Helper method to execute OpenAI API calls with error handling."""
    try:
        return func(*args, **kwargs)
    except openai.APIError as e:
        raise OpenAIAPIError(f"OpenAI API error occurred: {e}") from e
    except Exception as e:
        raise OpenAIAPIError(f"An unexpected error occurred during OpenAI API call: {e}") from e


class AgentLogicError(Exception):
    """Custom exception for errors originating from agent logic."""
    def __init__(self, message: str = "") -> None:
        super().__init__(message)


RESEARCH_ANALYSIS_PROMPT_TEMPLATE = (
    "Analyze the following project requirements and user stories. "
    "Break them down into distinct, structured tasks suitable for a software development team. "
    "Ensure each task has a clear title, description, and expected outcome.\n\n"
    "Requirements & User Stories:\n{content}"
)

def get_llm_client() -> OpenAI:
    """Returns an initialized OpenAI client."""
    api_key = get_openai_api_key()
    return OpenAI(api_key=api_key)


def test_connection() -> bool:
    """Tests the connection to the OpenAI API."""
    client = get_llm_client()
    try:
        client.models.list()
        return True
    except Exception:
        return False


def generate(prompt: str, model: str = OPENAI_MODEL_NAME) -> str:
    """Generates a response from the LLM."""
    client = get_llm_client()
    response = _call_openai_api(
        client.chat.completions.create,
        model=model,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content or ""


def chat(messages: List[Dict[str, str]], model: str = OPENAI_MODEL_NAME) -> str:
    """Sends a chat history to the LLM and returns the response."""
    client = get_llm_client()
    response = _call_openai_api(
        client.chat.completions.create, model=model, messages=messages
    )
    return response.choices[0].message.content or ""
