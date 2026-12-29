from agentverse.agents import Agent
from agentverse.errors import AgentLogicError
from agentverse.message import Message, TechnologySuggestionMessage, ResultMessage
from agentverse.registries import TECH_STACK
from typing import List, Optional, Any
import re

# Import necessary LangChain components
from langchain_core.runnables import Runnable
from langchain_core.runnables.base import RunnableSequence

class ResearchAgent(Agent, Runnable):
    """
    Research Agent: Analyzes project requirements and user stories.
    """
    def __init__(
        self,
        name: str,
        description: str,
        llm_client: Optional[Any] = None,
    ) -> None:
        # Initialize both Agent and Runnable base classes
        Agent.__init__(self, name, description, llm_client=llm_client)
        Runnable.__init__(self)


    def _call_llm(self, prompt: str) -> str:
        """Helper method to interact with the LLM client."""
        if not self.llm_client:
            raise ValueError("LLM client not initialized.")
        
        # If llm_client has a custom call method or standard openai-like interface, use it,
        # otherwise allow mocking _call_llm or calling client methods.
        if hasattr(self.llm_client, "complete"):
            return self.llm_client.complete(prompt)
        elif hasattr(self.llm_client, "completions"):
            response = self.llm_client.completions.create(
                model="gpt-3.5-turbo",
                prompt=prompt,
                max_tokens=150
            )
            return response.choices[0].text.strip()
        
        return f"LLM response for: {prompt}"

    def _match_domain(self, description: str) -> str:
        """Extract a domain keyword from the project description using simple keyword matching."""
        desc_lower = description.lower()
        for domain in TECH_STACK.keys():
            if domain in desc_lower:
                return domain
        return "general"

    @property
    def capabilities(self) -> List[str]:
        """Return the list of capabilities supported by this agent."""
        return ["technology_suggestion", "requirement_analysis"] # Added requirement_analysis capability

    def handle_message(self, message: Message) -> None:
        """Receive and acknowledge incoming messages."""
        print(f"ResearchAgent {self.name} received message from {message.sender}: {message.content}")

    def analyze_requirements(self, user_story: str) -> str:
        """Analyzes user stories to extract key requirements using LLM."""
        prompt = f"Analyze the following user story and extract the key requirements: '{user_story}'"
        return self._call_llm(prompt)

    def identify_technologies(self, requirements: str) -> str:
        """Identifies suitable technologies based on extracted requirements using LLM."""
        prompt = f"Based on these requirements, suggest a suitable technology stack: '{requirements}'"
        return self._call_llm(prompt)

    def suggest_technology_stack(self, project_description: str) -> str:
        """Suggests a technology stack based on the project description by first analyzing requirements."""
        # This method now uses the LLM-powered analysis methods
        requirements = self.analyze_requirements(project_description)
        return self.identify_technologies(requirements)

    def process_inbox(self, message: Message) -> None:
        """Handles incoming messages, including technology suggestions."""
        if isinstance(message, TechnologySuggestionMessage):
            suggestions = self.suggest_technology_stack(message.content)
            # In a real implementation, you would likely use a self.send_message(ResultMessage(sender=self.name, receiver=message.sender, content=suggestions))
            print(f"Sending ResultMessage to {message.sender}: {suggestions}")
        elif isinstance(message, Message): # Assuming general messages might contain user stories for analysis
            analysis_result = self.analyze_requirements(message.content)
            # In a real implementation, you would send this result back
            print(f"Sending analysis result to {message.sender}: {analysis_result}")
        else:
            self.handle_message(message)
            
    def search_sources(self, query: str) -> List[str]:
        """Searches external sources or documentation based on a query."""
        prompt = f"Search sources for: '{query}'"
        result = self._call_llm(prompt)
        return [result]

    def process_message(self, message: Any) -> Any:
        """Processes an incoming message using the Runnable interface by invoking it."""
        try:
            return self.invoke(message)
        except Exception as e:
            raise AgentLogicError(f"Error processing message in ResearchAgent {self.name}: {e}") from e

    def run(self, *args: Any, **kwargs: Any) -> None:
        """Placeholder run method for the initial workflow."""
        self._logger.info(f"ResearchAgent {self.name} starting run with args: {args}, kwargs: {kwargs}")
        pass

    # Implement the _invoke method required by the Runnable interface
    def _invoke(self, input: Any, config=None) -> Any:
        """Invoke the agent's logic, suitable for LangChain's Runnable."""
        # This method should handle the core logic that the Runnable executes.
        # It needs to decide how to interpret the 'input' based on the agent's purpose.
        # For ResearchAgent, input could be a project description, a user story, or a query.

        if isinstance(input, Message):
            # If the input is a message, process it through the existing message handling logic
            # Note: process_inbox prints, but a Runnable typically returns a value.
            # We might need to adapt process_inbox to return results or create a dedicated Runnable method.
            # For now, let's simulate returning a result.
            if isinstance(input, TechnologySuggestionMessage):
                return self.suggest_technology_stack(input.content)
            elif isinstance(input, Message): # General message
                return self.analyze_requirements(input.content)
            else:
                return f"Unhandled message type for Runnable: {type(input)}"
        elif isinstance(input, str):
            # If the input is a string, it might be a query or a description.
            # We can try to infer the intent or provide a general capability.
            # For simplicity, let's assume a string input is a query for search_sources.
            # A more robust implementation would involve parsing or a dedicated method.
            return self.search_sources(input)
        else:
            raise TypeError(f"Unsupported input type for ResearchAgent Runnable: {type(input)}")

    # Optional: Implement _stream, _batch, etc. if needed for other LangChain integrations.
    # For now, _invoke is the primary method for basic Runnable execution.
