import pytest
import openai
from unittest.mock import patch, MagicMock

from agentverse.llm import OpenAIAPIError, _call_openai_api, get_llm_client, RESEARCH_ANALYSIS_PROMPT_TEMPLATE, test_connection

def test_get_llm_client():
    """Test that get_llm_client returns an OpenAI client."""
    client = get_llm_client()
    assert isinstance(client, openai.OpenAI)

def test_call_openai_api_success():
    """Test successful API call."""
    mock_func = MagicMock()
    mock_func.return_value = "success"
    result = _call_openai_api(mock_func)
    assert result == "success"
    mock_func.assert_called_once()

def test_call_openai_api_api_error():
    """Test OpenAI API error handling."""
    mock_func = MagicMock()
    mock_func.side_effect = openai.APIError(message="API Error", body={}, status_code=500)
    with pytest.raises(OpenAIAPIError) as excinfo:
        _call_openai_api(mock_func)
    assert "OpenAI API error occurred: API Error" in str(excinfo.value)
    mock_func.assert_called_once()

def test_call_openai_api_unexpected_error():
    """Test handling of other unexpected errors."""
    mock_func = MagicMock()
    mock_func.side_effect = Exception("Unexpected error")
    with pytest.raises(OpenAIAPIError) as excinfo:
        _call_openai_api(mock_func)
    assert "An unexpected error occurred during OpenAI API call: Unexpected error" in str(excinfo.value)
    mock_func.assert_called_once()

def test_research_analysis_prompt_template():
    """Test the research analysis prompt template formatting."""
    content = "User stories and requirements here."
    expected_prompt = (
        "Analyze the following project requirements and user stories. "
        "Break them down into distinct, structured tasks suitable for a software development team. "
        "Ensure each task has a clear title, description, and expected outcome.\n\n"
        "Requirements & User Stories:\n" + content
    )
    formatted_prompt = RESEARCH_ANALYSIS_PROMPT_TEMPLATE.format(content=content)
    assert formatted_prompt == expected_prompt

# Mocking openai.OpenAI and its methods for testing get_llm_client and test_connection
@patch('agentverse.llm.get_openai_api_key', return_value='dummy_api_key')
@patch('openai.OpenAI', return_value=MagicMock())
def test_get_llm_client_with_mock(mock_openai_client, mock_get_openai_api_key):
    """Test get_llm_client with mocked dependencies."""
    client = get_llm_client()
    mock_openai_client.assert_called_once_with(api_key='dummy_api_key')
    assert isinstance(client, MagicMock)

@patch('agentverse.llm.get_llm_client')
def test_test_connection_success(mock_get_llm_client):
    """Test test_connection when API call is successful."""
    mock_client = MagicMock()
    mock_client.models.list.return_value = "success"
    mock_get_llm_client.return_value = mock_client
    assert test_connection() is True
    mock_client.models.list.assert_called_once()

@patch('agentverse.llm.get_llm_client')
def test_test_connection_failure(mock_get_llm_client):
    """Test test_connection when API call fails."""
    mock_client = MagicMock()
    mock_client.models.list.side_effect = Exception("Connection failed")
    mock_get_llm_client.return_value = mock_client
    assert test_connection() is False
    mock_client.models.list.assert_called_once()
