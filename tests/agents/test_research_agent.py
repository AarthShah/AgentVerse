from unittest.mock import patch, MagicMock
from agentverse.agents.research import ResearchAgent
from agentverse.message import TechnologySuggestionMessage, Message
import unittest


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

    def test_research_agent_identify_technologies(self):
        """
        Test that identify_technologies returns a list of technologies for a given project description.
        """
        with patch("agentverse.agents.research.get_llm_client") as mock_get_llm_client:
            mock_client = MagicMock()
            mock_get_llm_client.return_value = mock_client

            # Configure mock LLM response for identify_technologies
            mock_response_identify = MagicMock()
            mock_response_identify.choices = [MagicMock(message=MagicMock(content='["React", "Node.js", "Express"]'))]
            mock_client.chat.completions.create.side_effect = [mock_response_identify]

            agent = ResearchAgent(
                name="ResearchAgent",
                description="Analyzes project requirements and user stories.",
                user_stories=[]
            )

            project_description = "A front-end application with a server-side API."
            result = agent.identify_technologies(project_description)

            self.assertIsInstance(result, list)
            self.assertEqual(len(result), 3)
            self.assertIn("React", result)
            self.assertIn("Node.js", result)
            self.assertIn("Express", result)

    @patch("agentverse.agents.research.get_llm_client")
    def test_research_agent_process_message(self, mock_get_llm_client):
        """
        Test that process_message correctly handles different message types.
        """
        mock_client = MagicMock()
        mock_get_llm_client.return_value = mock_client

        agent = ResearchAgent(
            name="ResearchAgent",
            description="Analyzes project requirements and user stories.",
            user_stories=["As a user, I want to log in."]
        )

        # Mock internal methods
        mock_analyze_requirements = MagicMock()
        mock_identify_technologies = MagicMock()
        agent.analyze_requirements = mock_analyze_requirements
        agent.identify_technologies = mock_identify_technologies

        # Test with TechnologySuggestionMessage
        project_description = "A web application with a RESTful API."
        tech_message = TechnologySuggestionMessage(content=project_description)
        agent.process_message(tech_message)
        mock_identify_technologies.assert_called_once_with(project_description)

        # Test with a generic Message (should trigger analyze_requirements)
        requirement_message = Message(content="Analyze project requirements.")
        agent.process_message(requirement_message)
        mock_analyze_requirements.assert_called_once()

    def test_research_agent_analyze_requirements_with_no_user_stories(self):
        """
        Test that analyze_requirements returns an empty list when there are no user stories.
        """
        with patch("agentverse.agents.research.get_llm_client") as mock_get_llm_client:
            mock_client = MagicMock()
            mock_get_llm_client.return_value = mock_client

            # Mock LLM response to be empty or invalid
            mock_response_analyze = MagicMock()
            mock_response_analyze.choices = [MagicMock(message=MagicMock(content='[]'))]
            mock_client.chat.completions.create.side_effect = [mock_response_analyze]

            agent = ResearchAgent(
                name="ResearchAgent",
                description="Analyzes project requirements and user stories.",
                user_stories=[]
            )

            result = agent.analyze_requirements()
            self.assertIsInstance(result, list)
            self.assertEqual(len(result), 0)

    def test_research_agent_analyze_requirements_malformed_input(self, mock_get_llm_client):
        """
        Test that analyze_requirements handles malformed JSON input gracefully.
        """
        mock_client = MagicMock()
        mock_get_llm_client.return_value = mock_client

        # Configure mock LLM response with malformed JSON
        mock_response_analyze = MagicMock()
        mock_response_analyze.choices = [MagicMock(message=MagicMock(content='[{"task_id": "task-1", "description": "Implement login"}]invalid json'))]
        mock_client.chat.completions.create.side_effect = [mock_response_analyze]

        agent = ResearchAgent(
            name="ResearchAgent",
            description="Analyzes project requirements and user stories.",
            user_stories=["As a user, I want to log in."]
        )

        result = agent.analyze_requirements()
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 0)

    def test_research_agent_suggest_technology_stack_malformed_input(self, mock_get_llm_client):
        """
        Test that suggest_technology_stack handles malformed JSON input gracefully.
        """
        mock_client = MagicMock()
        mock_get_llm_client.return_value = mock_client

        # Configure mock LLM response with malformed JSON
        mock_response_suggest = MagicMock()
        mock_response_suggest.choices = [MagicMock(message=MagicMock(content='["FastAPI", "SQLAlchemy", "Alembic"]invalid json'))]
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
        self.assertEqual(len(result), 0)

    @patch("agentverse.agents.research.get_llm_client")
    def test_process_message_logic_error(self, mock_get_llm_client):
        from agentverse.errors import AgentLogicError
        agent = ResearchAgent(name="ResearchAgent", description="Test", user_stories=[])
        with patch.object(agent, 'handle_message', side_effect=Exception("Internal failure")):
            msg = Message(content="Test")
            with self.assertRaises(AgentLogicError):
                agent.process_message(msg)


if __name__ == "__main__":
    unittest.main()
