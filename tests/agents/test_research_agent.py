from unittest.mock import patch, MagicMock
from agentverse.agents.research import ResearchAgent
from agentverse.message import TechnologySuggestionMessage, Message


@patch("agentverse.agents.research.get_llm_client")
def test_research_agent_analyze_requirements(mock_get_llm_client):
    mock_client = MagicMock()
    mock_get_llm_client.return_value = mock_client

    # Configure mock LLM response for analyze_requirements
    mock_response_analyze = MagicMock()
    mock_response_analyze.choices = [MagicMock(message=MagicMock(content='[{"task_id": "task-1", "description": "Implement login"}]'))]
    mock_client.chat.completions.create.side_effect = [mock_response_analyze]


    agent = ResearchAgent(
        name="ResearchAgent",
        description="Analyzes project requirements and user stories.",
        user_stories=["As a user, I want to log in."]
    )

    result = agent.analyze_requirements()
    assert isinstance(result, list)
    assert len(result) == 1

def test_research_agent_suggest_technology_stack():
    with patch("agentverse.agents.research.get_llm_client") as mock_get_llm_client:
        mock_client = MagicMock()
        mock_get_llm_client.return_value = mock_client

        # Configure mock LLM response for suggest_technology_stack
        mock_response_suggest = MagicMock()
        mock_response_suggest.choices = [MagicMock(message=MagicMock(content='["FastAPI", "SQLAlchemy", "Alembic"]'))]
        mock_client.chat.completions.create.side_effect = [mock_response_suggest]

        agent = ResearchAgent(
            name="ResearchAgent",
            description="Analyzes project requirements and user stories.",
            user_stories=[]
        )

        project_description = "A web application with a RESTful API and a PostgreSQL database."
        message = TechnologySuggestionMessage(content=project_description)
        result = agent.handle_message(message)

        assert isinstance(result, list)
        assert len(result) == 3
        assert "FastAPI" in result
        assert "SQLAlchemy" in result
        assert "Alembic" in result
import unittest
from unittest.mock import patch, MagicMock
from agentverse.agents.research import ResearchAgent
from agentverse.message import TechnologySuggestionMessage, Message


class TestResearchAgent(unittest.TestCase):
    @patch("agentverse.agents.research.get_llm_client")
    def test_research_agent_analyze_requirements(self, mock_get_llm_client):
        mock_client = MagicMock()
        mock_get_llm_client.return_value = mock_client

        # Configure mock LLM response for analyze_requirements
        mock_response_analyze = MagicMock()
        mock_response_analyze.choices = [MagicMock(message=MagicMock(content='[{"task_id": "task-1", "description": "Implement login"}]'))]
        mock_client.chat.completions.create.side_effect = [mock_response_analyze]

        agent = ResearchAgent(
            name="ResearchAgent",
            description="Analyzes project requirements and user stories.",
            user_stories=["As a user, I want to log in."]
        )

        result = agent.analyze_requirements()
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 1)

    def test_research_agent_suggest_technology_stack(self):
        with patch("agentverse.agents.research.get_llm_client") as mock_get_llm_client:
            mock_client = MagicMock()
            mock_get_llm_client.return_value = mock_client

            # Configure mock LLM response for suggest_technology_stack
            mock_response_suggest = MagicMock()
            mock_response_suggest.choices = [MagicMock(message=MagicMock(content='["FastAPI", "SQLAlchemy", "Alembic"]'))]
            mock_client.chat.completions.create.side_effect = [mock_response_suggest]

            agent = ResearchAgent(
                name="ResearchAgent",
                description="Analyzes project requirements and user stories.",
                user_stories=[]
            )

            project_description = "A web application with a RESTful API and a PostgreSQL database."
            message = TechnologySuggestionMessage(content=project_description)
            result = agent.handle_message(message)

            self.assertIsInstance(result, list)
            self.assertEqual(len(result), 3)
            self.assertIn("FastAPI", result)
            self.assertIn("SQLAlchemy", result)
            self.assertIn("Alembic", result)


if __name__ == "__main__":
    unittest.main()
