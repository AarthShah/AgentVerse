from typing import List, Dict, Any
from agentverse.agents import Agent
from agentverse.task import Task
from agentverse.llm import get_llm_client
from agentverse.message import Message

class ManagerAgent(Agent):
    """Manages task orchestration and agent assignment within AgentVerse."""

    def __init__(self, name: str, description: str, managed_agents: List[str] = None, agents: List[Agent] = None, **kwargs):
        super().__init__(name, description, **kwargs)
        self.managed_agents = managed_agents or []
        self.inbox: List[Message] = []
        self.task_queue: List[Task] = []
        self.llm_client = get_llm_client() # Initialize LLM client here
        self.agents: Dict[str, Agent] = {agent.name.lower(): agent for agent in (agents or [])}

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

        assigned_agent_obj = None
        if best_agent:
            task.assigned_agent = best_agent
            task.status = "assigned"
            assigned_agent_obj = self.agents.get(best_agent.lower())
            print(f"Assigning task {task.task_id} ('{task.description}') to {best_agent} with score {highest_score}")
        else:
            # Fallback to the first agent if no specific match found
            if self.managed_agents:
                fallback_agent = self.managed_agents[0]
                task.assigned_agent = fallback_agent
                task.status = "assigned"
                assigned_agent_obj = self.agents.get(fallback_agent.lower())
                print(f"No specific agent found for task {task.task_id}. Assigning to fallback agent {fallback_agent}.")
            else:
                print("No agents available to assign task.")

        if assigned_agent_obj:
            # Send message or task directly to the agent instance if needed
            pass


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
            print(f"ManagerAgent {self.name} processing message from {message.sender}: {message.content}")
            
            # Handle ResultMessage or task completion/result messages
            content_str = str(message.content)
            if "Task completed:" in content_str or message.sender.lower() in ["developeragent", "testingagent", "securityagent", "researchagent"]:
                # Attempt to extract task id or content info
                task_id = None
                if "Task completed:" in content_str:
                    try:
                        task_id = content_str.split("Task completed:")[1].split()[0].strip(",")
                    except IndexError:
                        pass
                
                if task_id:
                    for task in self.task_queue:
                        if task.task_id == task_id:
                            task.status = "completed"
                            print(f"Manager received completion for task {task_id}")
                            break

                # If code was generated by a developer agent, automatically queue a testing/security follow-up task
                if message.sender.lower() == "developeragent":
                    follow_up_task_id = f"T_{len(self.task_queue) + 1}"
                    follow_up_task = Task(
                        task_id=follow_up_task_id,
                        description=f"Test and verify code produced by {message.sender}.",
                        status="pending",
                        dependencies=[]
                    )
                    self.task_queue.append(follow_up_task)
                    print(f"Manager queued follow-up testing task {follow_up_task_id} based on output from {message.sender}.")
        
        self.inbox.clear()

    def run(self, *args, **kwargs):
        """Run the manager agent's primary loop."""
        print(f"ManagerAgent {self.name} starting its run loop.")
        # Initial orchestration to set up the first task
        self.orchestrate_task()
        # Process incoming messages (such as ResultMessage containing generated code)
        self.process_inbox()
        print(f"ManagerAgent {self.name} finished its initial run.")
