import json
import os
from typing import List, Dict, Any, Optional
from agentverse.agents import Agent
from agentverse.errors import AgentLogicError
from agentverse.task import Task
from agentverse.llm import get_llm_client
from agentverse.message import Message

class ManagerAgent(Agent):
    """
    Manages task orchestration and agent assignment within AgentVerse.
    
    The ManagerAgent oversees the lifecycle of software development tasks by evaluating
    task requirements, matching them against registered agent capabilities, assigning tasks
    to the most appropriate specialized agents, and processing incoming messages and results.
    """

    managed_agents: List[str]
    inbox: List[Message]
    task_queue: List[Task]
    llm_client: Any
    agents: Dict[str, Agent]

    def __init__(self, name: str, description: str, managed_agents: Optional[List[str]] = None, agents: Optional[List[Agent]] = None, **kwargs: Any) -> None:
        """
        Initializes the ManagerAgent with managed agents, task queues, and capability mappings.

        Args:
            name (str): The name of the manager agent.
            description (str): A brief description of the manager agent's purpose.
            managed_agents (List[str], optional): List of agent names managed by this manager.
            agents (List[Agent], optional): List of actual Agent instances available for lookup.
            **kwargs: Additional keyword arguments passed to the parent Agent class.
        """
        super().__init__(name, description, **kwargs)
        self.managed_agents = managed_agents or []
        self.inbox: List[Message] = []
        self.task_queue: List[Task] = []
        self.llm_client = get_llm_client() # Initialize LLM client here
        self.agents: Dict[str, Agent] = {agent.name.lower(): agent for agent in (agents or [])}

    def get_agent_capabilities(self) -> Dict[str, Dict[str, Any]]:
        """
        Retrieves a structured dictionary of agent capabilities loaded from the configuration file.

        Reads from the 'agent_capabilities.json' configuration file to fetch keyword mappings,
        tools, and domain expertise associated with each specialized agent, facilitating informed
        task routing and scoring.

        Returns:
            Dict[str, Dict[str, Any]]: A dictionary mapping agent names to their capabilities configuration.
        """
        config_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "config",
            "agent_capabilities.json"
        )
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def assign_task(self, task: Task) -> None:
        """
        Assigns a given task to the most appropriate specialized agent based on capabilities scoring.

        Evaluates the task description against loaded capability keywords and specialized role matching rules,
        calculating a suitability score for each managed agent. The task is then assigned to the agent
        with the highest score, falling back to the first available managed agent if no strong match is found.

        Args:
            task (Task): The task instance to be evaluated and assigned.
        """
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
            elif agent_name.lower() == "researchagent" and ("research" in task_description_lower or "analyze" in task_description_lower or "technology" in task_description_lower or "stack" in task_description_lower or "technologysuggestionmessage" in task_description_lower):
                score += 2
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
            # Pass tech_stack_info if available
            if hasattr(task, 'tech_stack_info') and task.tech_stack_info:
                assigned_agent_obj.inbox.append(Message(sender=self.name, content=f"Technology Stack: {task.tech_stack_info}", message_type="technology_info"))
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


    def assign_task(self, task: Task, tech_stack_info: str = None) -> None:
        """
        Assigns a given task to the most appropriate specialized agent based on capabilities scoring.

        Evaluates the task description against loaded capability keywords and specialized role matching rules,
        calculating a suitability score for each managed agent. The task is then assigned to the agent
        with the highest score, falling back to the first available managed agent if no strong match is found.

        Args:
            task (Task): The task instance to be evaluated and assigned.
            tech_stack_info (str, optional): Relevant technology stack information to assist in assignment.
        """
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
            elif agent_name.lower() == "researchagent" and ("research" in task_description_lower or "analyze" in task_description_lower or "technology" in task_description_lower or "stack" in task_description_lower or "technologysuggestionmessage" in task_description_lower):
                score += 2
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
            # Pass tech_stack_info if available
            if tech_stack_info:
                # Add technology information as a message to the assigned agent's inbox
                # This assumes the assigned agent will pick it up or it influences its next action
                if assigned_agent_obj:
                    assigned_agent_obj.inbox.append(Message(sender=self.name, content=f"Technology Stack Information: {tech_stack_info}", message_type="technology_info"))
        else:
            # Fallback to the first agent if no specific match found
            if self.managed_agents:
                fallback_agent = self.managed_agents[0]
                task.assigned_agent = fallback_agent
                task.status = "assigned"
                assigned_agent_obj = self.agents.get(fallback_agent.lower())
                print(f"No specific agent found for task {task.task_id}. Assigning to fallback agent {fallback_agent}.")
                # Pass tech_stack_info if available for fallback assignment
                if tech_stack_info and assigned_agent_obj:
                    assigned_agent_obj.inbox.append(Message(sender=self.name, content=f"Technology Stack Information: {tech_stack_info}", message_type="technology_info"))
            else:
                print("No agents available to assign task.")

        if assigned_agent_obj:
            # Send message or task directly to the agent instance if needed
            pass


    def orchestrate_task(self) -> None:
        """
        Orchestrates the workflow by queueing initial tasks and processing pending items.

        Initializes the workflow queue with starting tasks (such as code generation requirements)
        and iterates through pending queue tasks to route them via `assign_task`.
        """
        
        # Define the initial task for the DeveloperAgent
        initial_task = Task(
            task_id="T0",
            description="Generate a simple 'Hello World' Python application.",
            status="pending",
            dependencies=[]
        )
        # In a more complex scenario, this initial task might come from an external input or a research agent.
        # For now, we'll hardcode it. If this were a new feature, we'd check for tech_stack_info here.
        # For example: if 'new feature development' in initial_task.description.lower():
        #    initial_task.tech_stack_info = "Python, Flask, SQLAlchemy" # Example tech stack

        self.task_queue.append(initial_task)

        # Process tasks from the queue
        # Process tasks from the queue
        while self.task_queue:
            task = self.task_queue.pop(0) # Get the next task
            if task.status == "pending":
                # Pass relevant tech stack info if available on the task
                tech_stack_info = getattr(task, 'tech_stack_info', None)
                self.assign_task(task, tech_stack_info=tech_stack_info) # Use the improved assign_task method
            elif task.status == "completed":
                print(f"Task {task.task_id} is already completed.")
            # Note: if task.status is 'assigned', it means it's waiting for execution or result.
            # The manager doesn't re-assign 'assigned' tasks in this loop.

    def process_inbox(self) -> None:
        """
        Iterates through the agent's inbox, processes incoming messages, and clears the inbox.

        Evaluates incoming messages for task completion statuses or result data from specialized agents.
        Updates corresponding task statuses in the queue and automatically triggers follow-up tasks
        (such as testing or security verification tasks) when output is received from development agents.
        """
        if not self.inbox:
            return
        
        for message in self.inbox:
            try:
                print(f"ManagerAgent {self.name} processing message from {message.sender}: {message.content}")
                
                content_str = str(message.content)
                task_id = None
                tech_stack_info = None

                # Check for technology suggestion messages first
                if message.message_type == "technology_suggestion":
                    tech_stack_info = content_str
                    print(f"Manager received technology suggestion: {tech_stack_info}")
            
                # Handle VulnerabilityReportMessage
                elif message.message_type == "VulnerabilityReportMessage":
                    self.handle_vulnerability_report(message)

                # Check for bug report messages
                elif message.message_type == "bug_report":
                    self.handle_bug_report(message)

                # Check for task completion or result messages
                elif "Task completed:" in content_str:
                    try:
                        task_id = content_str.split("Task completed:")[1].split()[0].strip(",")
                    except IndexError:
                        print(f"ManagerAgent {self.name} could not parse task ID from message: {content_str}")
                
                if task_id:
                    task_found = False
                    for task in self.task_queue:
                        if task.task_id == task_id:
                            task.status = "completed"
                            print(f"Manager received completion for task {task_id}")
                            task_found = True
                            break
                    if not task_found:
                        print(f"ManagerAgent {self.name} could not find task {task_id} in task queue.")

                # If code was generated by a developer agent, automatically queue a testing/security follow-up task
                if message.sender.lower() == "developeragent":
                    follow_up_task_id = f"T_{len(self.task_queue) + 1}"
                    follow_up_task = Task(
                        task_id=follow_up_task_id,
                        description=f"Test and verify code produced by {message.sender}.",
                        status="pending",
                        dependencies=[]
                    )
                    # If we have a pending tech stack info, attach it to this follow-up task
                    if tech_stack_info:
                        follow_up_task.tech_stack_info = tech_stack_info
                        print(f"Manager attached technology suggestion '{tech_stack_info}' to follow-up task {follow_up_task_id}.")
                        tech_stack_info = None # Clear the suggestion after use

                    self.task_queue.append(follow_up_task)
                    print(f"Manager queued follow-up testing task {follow_up_task_id} based on output from {message.sender}.")

            except Exception as e:
                print(f"ManagerAgent {self.name} encountered an error processing message from {message.sender}: {e}")
                # Optionally, you could create a task to investigate this error or notify a human operator.

        self.inbox.clear()

    def process_message(self, message: Message | Any) -> None:
        """Processes an incoming message, handling different message types."""
        try:
            if isinstance(message, Message):
                self.inbox.append(message)
                self.process_inbox()
            else:
                # Handle other message types or log an unsupported message type
                print(f"ManagerAgent {self.name} received an unsupported message type: {type(message)}")
        except Exception as e:
            # Catch any internal logic errors during message processing
            raise AgentLogicError(f"Error processing message in ManagerAgent {self.name}: {e}") from e

    def handle_vulnerability_report(self, message: Message) -> None:
        """
        Handles incoming vulnerability reports from security agents.

        Extracts vulnerability details and creates a new task for the Developer Agent to fix the vulnerability.

        Args:
            message (Message): The VulnerabilityReportMessage containing vulnerability details.
        """
        vulnerability_details = message.content
        print(f"ManagerAgent {self.name} received vulnerability report: {vulnerability_details}")

        # Create a new task for the Developer Agent to fix the vulnerability
        new_task_id = f"SECFIX_{len(self.task_queue) + 1}"
        fix_task = Task(
            task_id=new_task_id,
            description=f"Fix security vulnerability: {vulnerability_details}",
            status="pending",
            dependencies=[]
        )
        self.task_queue.append(fix_task)
        print(f"ManagerAgent {self.name} created a new security fix task: {new_task_id}")

    def handle_bug_report(self, message: Message) -> None:
        """
        Handles incoming bug reports from testing agents.

        Extracts bug details and creates a new task for the Developer Agent to fix the bug.

        Args:
            message (Message): The BugReportMessage containing bug details.
        """
        bug_details = message.content
        print(f"ManagerAgent {self.name} received bug report: {bug_details}")

        # Create a new task for the Developer Agent to fix the bug
        # This assumes the DeveloperAgent is capable of understanding and fixing bugs described in the message content.
        new_task_id = f"BUGFIX_{len(self.task_queue) + 1}"
        fix_task = Task(
            task_id=new_task_id,
            description=f"Fix bug reported: {bug_details}",
            status="pending",
            dependencies=[]
        )
        self.task_queue.append(fix_task)
        print(f"ManagerAgent {self.name} created a new bug fix task: {new_task_id}")

    def run(self, *args, **kwargs):
        """
        Executes the manager agent's primary lifecycle loop.

        Triggers task orchestration to set up initial goals and processes incoming messages
        from the inbox to handle results and coordinate subsequent development steps.
        """
        print(f"ManagerAgent {self.name} starting its run loop.")
        # Initial orchestration to set up the first task
        self.orchestrate_task()
        # Process incoming messages (such as ResultMessage containing generated code)
        self.process_inbox()
        print(f"ManagerAgent {self.name} finished its initial run.")
