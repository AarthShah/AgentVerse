from typing import List, Dict, Any
from agentverse.agents import Agent
from agentverse.task import Task
from agentverse.llm import get_llm_client
from agentverse.message import Message

class ManagerAgent(Agent):
    """Manages task orchestration and agent assignment within AgentVerse."""

    def __init__(self, name: str, description: str, managed_agents: List[str] = None, **kwargs):
        super().__init__(name, description, **kwargs)
        self.managed_agents = managed_agents or []
        self.inbox: List[Message] = []
        self.task_queue: List[Task] = []
        self.llm_client = get_llm_client() # Initialize LLM client here

    def assign_task(self, task: Task) -> None:
        """Assign a task to the most appropriate agent based on task description and agent capabilities."""
        if not self.managed_agents:
            print("No agents available to assign task.")
            return

        best_agent = None
        highest_score = -1

        # Simple keyword-based scoring for demonstration. A more sophisticated approach
        # would involve using an LLM to assess task-agent suitability.
        task_description_lower = task.description.lower()

        for agent_name in self.managed_agents:
            # Assuming agent objects are accessible or their capabilities can be queried.
            # For now, we'll simulate by checking agent names and assume capabilities.
            # In a real system, you'd likely fetch agent objects and inspect their 'tools' or 'capabilities'.
            score = 0
            if "code" in task_description_lower or "develop" in task_description_lower or "generate" in task_description_lower:
                if "developer" in agent_name.lower():
                    score += 2
                if "testing" in agent_name.lower(): # Developer might need testing too
                    score += 1
            if "test" in task_description_lower or "verify" in task_description_lower:
                if "testing" in agent_name.lower():
                    score += 2
                if "developer" in agent_name.lower(): # Developer might be involved in fixing tests
                    score += 1
            if "research" in task_description_lower or "analyze" in task_description_lower:
                if "research" in agent_name.lower():
                    score += 2
            if "manage" in task_description_lower or "orchestrate" in task_description_lower:
                 if "manager" in agent_name.lower():
                    score += 2

            # Add a baseline score if the agent has relevant tools (simplified check)
            # In a real scenario, you'd access agent.tools or similar.
            if agent_name.lower() == "developeragent" and ("code" in task_description_lower or "develop" in task_description_lower):
                score += 1
            elif agent_name.lower() == "testingagent" and ("test" in task_description_lower or "verify" in task_description_lower):
                score += 1
            elif agent_name.lower() == "researchagent" and ("research" in task_description_lower or "analyze" in task_description_lower):
                score += 1
            elif agent_name.lower() == "manageragent" and ("manage" in task_description_lower or "orchestrate" in task_description_lower):
                score += 1


            if score > highest_score:
                highest_score = score
                best_agent = agent_name

        if best_agent:
            task.assigned_agent = best_agent
            task.status = "assigned"
            print(f"Assigning task {task.task_id} ('{task.description}') to {best_agent} with score {highest_score}")
        else:
            # Fallback to the first agent if no specific match found
            fallback_agent = self.managed_agents[0]
            task.assigned_agent = fallback_agent
            task.status = "assigned"
            print(f"No specific agent found for task {task.task_id}. Assigning to fallback agent {fallback_agent}.")


    def orchestrate_task(self) -> None:
        """Orchestrate a list of tasks and assign them to available agents."""
        
        # Define the initial task for the DeveloperAgent
        initial_task = Task(
            task_id="T0",
            description="Generate a simple 'Hello World' Python application.",
            status="pending",
            dependencies=[]
        )
        self.task_queue.append(initial_task)

        # Process tasks from the queue
        while self.task_queue:
            task = self.task_queue.pop(0) # Get the next task
            if task.status == "pending":
                self.assign_task(task) # Use the improved assign_task method
            elif task.status == "completed":
                print(f"Task {task.task_id} is already completed.")
            # Note: if task.status is 'assigned', it means it's waiting for execution or result.
            # The manager doesn't re-assign 'assigned' tasks in this loop.

    def process_inbox(self) -> None:
        """Iterate through the agent's inbox, process messages, and clear the inbox."""
        if not self.inbox:
            return
        
        for message in self.inbox:
            # Process message based on type or content
            print(f"ManagerAgent {self.name} processing message from {message.sender}: {message.content}")
            # Example: If a task completion message is received, update task status
            if message.content.startswith("Task completed:"):
                task_id = message.content.split(":")[1].strip()
                for task in self.task_queue: # Check task_queue for pending tasks
                    if task.task_id == task_id:
                        task.status = "completed"
                        print(f"Manager received completion for task {task_id}")
                        break
                # Also check tasks that have already been assigned
                # This would require a different structure to track assigned tasks if they are not in task_queue
        
        self.inbox.clear()

    def run(self, *args, **kwargs):
        """Run the manager agent's primary loop."""
        print(f"ManagerAgent {self.name} starting its run loop.")
        # Initial orchestration to set up the first task
        self.orchestrate_task()
        # Process incoming messages (such as ResultMessage containing generated code)
        self.process_inbox()
    def get_agent_capabilities(self) -> Dict[str, Dict[str, Any]]:
        """
        Returns a structured dictionary of agent capabilities.
        This helps in making more informed task assignments.
        """
        return {
            "developeragent": {
                "description": "Generates code based on structured tasks and requirements.",
                "keywords": ["code", "develop", "generate", "implementation", "script"],
                "tools": ["code_generation"]
            },
            "researchagent": {
                "description": "Analyzes project requirements and user stories.",
                "keywords": ["research", "analyze", "requirements", "document", "plan", "gather info"],
                "tools": ["information_retrieval", "analysis"]
            },
            "testingagent": {
                "description": "Generates test cases for given code.",
                "keywords": ["test", "verify", "debug", "quality assurance", "validation"],
                "tools": ["test_generation", "code_execution"]
            },
            "manageragent": {
                "description": "Manages task orchestration and agent assignment.",
                "keywords": ["manage", "orchestrate", "assign", "coordinate", "supervise"],
                "tools": ["task_management", "agent_management"]
            }
        }

    def assign_task(self, task: Task) -> None:
        """Assign a task to the most appropriate agent based on task description and agent capabilities."""
        if not self.managed_agents:
            print("No agents available to assign task.")
            return

        agent_capabilities = self.get_agent_capabilities()
        best_agent = None
        highest_score = -1

        task_description_lower = task.description.lower()

        for agent_name in self.managed_agents:
            score = 0
            # Normalize agent_name to check against capabilities keys (e.g., 'developeragent' vs 'DeveloperAgent')
            normalized_agent_name = agent_name.lower() 

            if normalized_agent_name in agent_capabilities:
                capabilities = agent_capabilities[normalized_agent_name]
                
                # Score based on keywords
                for keyword in capabilities["keywords"]:
                    if keyword in task_description_lower:
                        score += 1 # Simple increment, could be weighted

                # Score based on tools (if applicable and relevant to task)
                # This part is more complex and might require deeper integration
                # For now, we'll keep it simple and focus on keywords.
                
                # Example of tool-based scoring (simplified):
                # if "code_generation" in capabilities["tools"] and ("code" in task_description_lower or "develop" in task_description_lower):
                #     score += 2

            # Simple check for direct name match if capabilities aren't granular enough
            if agent_name.lower() == "developeragent" and ("code" in task_description_lower or "develop" in task_description_lower):
                score += 1
            elif agent_name.lower() == "testingagent" and ("test" in task_description_lower or "verify" in task_description_lower):
                score += 1
            elif agent_name.lower() == "researchagent" and ("research" in task_description_lower or "analyze" in task_description_lower):
                score += 1
            elif agent_name.lower() == "manageragent" and ("manage" in task_description_lower or "orchestrate" in task_description_lower):
                 score += 1

            if score > highest_score:
                highest_score = score
                best_agent = agent_name

        if best_agent:
            task.assigned_agent = best_agent
            task.status = "assigned"
            print(f"Assigning task {task.task_id} ('{task.description}') to {best_agent} with score {highest_score}")
        else:
            # Fallback to the first agent if no specific match found
            if self.managed_agents:
                fallback_agent = self.managed_agents[0]
                task.assigned_agent = fallback_agent
                task.status = "assigned"
                print(f"No specific agent found for task {task.task_id}. Assigning to fallback agent {fallback_agent}.")
            else:
                print("No agents available to assign task.")


    def orchestrate_task(self) -> None:
        """Orchestrate a list of tasks and assign them to available agents."""
        
        # Define the initial task for the DeveloperAgent
        initial_task = Task(
            task_id="T0",
            description="Generate a simple 'Hello World' Python application.",
            status="pending",
            dependencies=[]
        )
        self.task_queue.append(initial_task)

        # Process tasks from the queue
        while self.task_queue:
            task = self.task_queue.pop(0) # Get the next task
            if task.status == "pending":
                self.assign_task(task) # Use the improved assign_task method
            elif task.status == "completed":
                print(f"Task {task.task_id} is already completed.")
            # Note: if task.status is 'assigned', it means it's waiting for execution or result.
            # The manager doesn't re-assign 'assigned' tasks in this loop.

    def process_inbox(self) -> None:
        """Iterate through the agent's inbox, process messages, and clear the inbox."""
        if not self.inbox:
            return
        
        for message in self.inbox:
            # Process message based on type or content
            print(f"ManagerAgent {self.name} processing message from {message.sender}: {message.content}")
            # Example: If a task completion message is received, update task status
            if message.content.startswith("Task completed:"):
                task_id = message.content.split(":")[1].strip()
                for task in self.task_queue: # Check task_queue for pending tasks
                    if task.task_id == task_id:
                        task.status = "completed"
                        print(f"Manager received completion for task {task_id}")
                        break
                # Also check tasks that have already been assigned
                # This would require a different structure to track assigned tasks if they are not in task_queue
        
        self.inbox.clear()

    def run(self, *args, **kwargs):
        """Run the manager agent's primary loop."""
        print(f"ManagerAgent {self.name} starting its run loop.")
        # Initial orchestration to set up the first task
        self.orchestrate_task()
        # Process incoming messages (such as ResultMessage containing generated code)
        self.process_inbox()
        print(f"ManagerAgent {self.name} finished its initial run.")
