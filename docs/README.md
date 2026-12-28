# AgentVerse Documentation

## Agent Base Class & AgentRegistry

AgentVerse uses a modular architecture for its agents, anchored by the abstract `Agent` base class and managed via the `AgentRegistry`.

### Agent Base Class & LangChain Integration
The `Agent` base class defines the standard interface and common functionalities for all specialized agents in AgentVerse, handling properties such as `name`, `description`, and message routing capabilities.

#### LangChain Orchestration
Agents are integrated with LangChain for orchestration, utilizing the `Runnable` interface. This allows agents to be composed into complex workflows, enabling seamless task execution, state management, and chaining of agent operations. By leveraging `Runnable`, AgentVerse agents can be easily integrated into larger LangChain-based pipelines, allowing for more robust and scalable agent interactions.

### AgentRegistry
The `AgentRegistry` acts as a central registry for discovering, instantiating, and managing agents across the platform, facilitating clean modularity and reusability.

**Example Usage:**

```python
from agentverse.agents.registry import AgentRegistry

# Register or retrieve agents via the registry
agent_class = AgentRegistry.get_agent("ResearchAgent")
agent = agent_class(name="ResearchAgent", description="Analyzes project requirements.")
```

## Research Agent

The Research Agent is responsible for analyzing initial project requirements and user stories. It breaks down user stories, identifies key features, spots potential ambiguities, and outlines high-level technical considerations to generate structured tasks for the development lifecycle.

During the requirement analysis phase, the Research Agent ingests stakeholder inputs, extracts functional and non‑functional requirements, and produces a clear, prioritized list of tasks. It collaborates with the Manager Agent to assign these tasks to appropriate downstream agents, ensuring that the development pipeline starts with well‑defined objectives.

### Technology Stack Suggestions

The Research Agent can suggest appropriate technologies and libraries for a given project based on its requirements. To request technology suggestions, send a `TechnologySuggestionMessage` to the Research Agent.

**Example Usage:**

```python
from agentverse.agents.research import TechnologySuggestionMessage

# Assuming 'research_agent' is an instance of ResearchAgent
project_description = "A web application for real-time collaborative code editing."
message = TechnologySuggestionMessage(project_description=project_description)
response = research_agent.handle_message(message)
print(response.content)
```

**Expected Output:**

The agent will respond with a summary of recommended technologies and libraries, such as:

```
Based on the project description for a real-time collaborative code editor, here are some suggested technologies:

**Frontend:**
- Framework: React, Vue.js, or Angular
- State Management: Redux, Zustand, or Vuex
- Real-time Communication: WebSockets (Socket.IO, or native)

**Backend:**
- Language: Node.js, Python (with frameworks like Django/Flask/FastAPI), or Go
- Database: PostgreSQL, MongoDB, or Redis (for caching/real-time data)
- Real-time Communication: Socket.IO, or a dedicated WebSocket library

**Other Considerations:**
- Version Control: Git (GitHub, GitLab, Bitbucket)
- Deployment: Docker, Kubernetes, AWS/GCP/Azure

This stack provides a robust foundation for building a scalable and efficient real-time collaborative code editing application.
```

## Security Agent

The Security Agent is responsible for auditing codebases, performing vulnerability scans, and checking code for common security issues to ensure secure application development.

### Basic Vulnerability Detection

The Security Agent supports detecting a small set of common security vulnerabilities, including:
- Hardcoded API keys or secrets
- SQL injection patterns
- Insecure use of eval or exec

**Example Usage:**

```python
from agentverse.agents.security import SecurityAgent, SecurityScanMessage

# Assuming 'security_agent' is an instance of SecurityAgent
code_snippet = "query = f'SELECT * FROM users WHERE username = {username}'"
message = SecurityScanMessage(code=code_snippet)
response = security_agent.handle_message(message)
print(response.content)
```

## Communication Hub

The `CommunicationHub` manages message routing, subscriptions, and broadcasting between agents in AgentVerse. It provides a robust, centralized message broker mechanism to decouple agent communication.

### CommunicationHub API

- `register_agent(agent: Agent)`: Registers an agent with the hub.
- `unregister_agent(agent_name: str)`: Unregisters an agent from the hub by name.
- `send_message(sender_name: str, recipient_name: str, message: Message)`: Routes a message from a sender to a specific recipient.
- `broadcast(sender_name: str, message: Message)`: Broadcasts a message to all registered agents except the sender.

**Example Usage:**

```python
from agentverse.hub import CommunicationHub
from agentverse.message import Message
from agentverse.agents.base import Agent

# Initialize the hub
hub = CommunicationHub()

# Register agents
hub.register_agent(agent_a)
hub.register_agent(agent_b)

# Send a message through the hub
message = Message(sender="AgentA", content="Hello AgentB")
hub.send_message(sender_name="AgentA", recipient_name="AgentB", message=message)
```

### Migration Steps for Custom Agents

When upgrading custom agents to work with the updated `CommunicationHub` architecture:

1. **Accept `hub` in `__init__`**: Ensure your custom agent's constructor accepts a `CommunicationHub` instance and passes it to the `Agent` base class:
   ```python
   class CustomAgent(Agent):
       def __init__(self, name: str, description: str, hub: CommunicationHub):
           super().__init__(name, description, hub)
   ```
2. **Use `self.send_message()`**: Update any direct message-sending logic to utilize the agent's built-in communication methods bound to the hub:
   ```python
   # Old approach (direct references)
   # recipient.receive(message)

   # New approach
   self.send_message(recipient, message)
   ```
3. **Automatic Registration**: Ensure your agent is registered with the `CommunicationHub` upon initialization or via the hub's `register_agent` method so it can receive routed messages.
