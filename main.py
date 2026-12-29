from agentverse.agents.manager import ManagerAgent
from agentverse.agents.research import ResearchAgent
from agentverse.agents.tech_registry import AgentRegistry
from agentverse.communication import CommunicationHub
from agentverse.llm import get_llm_client
from agentverse.logging import get_logger
from agentverse.message import TaskMessage
from agentverse.task import Task
from langchain_core.runnables import RunnableLambda

import argparse

def main():
    parser = argparse.ArgumentParser(description="AgentVerse Project Initiation CLI")
    parser.add_argument("--requirement", type=str, action="append", help="Initial user requirement or user story")
    parser.add_argument("--description", type=str, default="Secure user authentication and API data retrieval.", help="Project description")
    args = parser.parse_args()

    print("AgentVerse is starting...")

    user_stories = args.requirement if args.requirement else [
        "As a user, I want to securely log in with my username and password.",
        "As a user, I want to retrieve my account profile data via an API endpoint."
    ]

    # Instantiate the ResearchAgent and analyze requirements
    llm_client = get_llm_client()
    researcher = ResearchAgent(
        name="Researcher",
        description="Analyzes project requirements and user stories.",
        llm_client=llm_client,
        user_stories=user_stories
    )

    print("Analyzing project requirements and user stories...")
    analyzed_tasks = researcher.analyze_requirements()
    print(f"Generated tasks from requirements: {analyzed_tasks}")

    print("Suggesting technology stack for the project requirements...")
    tech_stack = researcher.suggest_technology_stack(args.description)
    print(f"Suggested technology stack: {tech_stack}")

    # Create sample tasks
    task1 = Task(task_id="1", description="Develop user authentication module.")
    task2 = Task(task_id="2", description="Implement API endpoints for data retrieval.")
    task3 = Task(task_id="3", description="Write unit tests for the authentication module.")
    task4 = Task(task_id="4", description="Set up CI/CD pipeline.")

    sample_tasks = [task1, task2, task3, task4]

    # Instantiate the AgentRegistry and fetch specialized agents
    registry = AgentRegistry()
    developer = registry.get_agent("developer", name="Developer", description="Generates code based on structured tasks.", llm_client=llm_client)
    testing_agent = registry.get_agent("testing", name="Tester", description="Generates test cases for given code.", llm_client=llm_client)
    security_agent = registry.get_agent("security", name="Security", description="Performs vulnerability scans.", llm_client=llm_client)

    # Instantiate the ManagerAgent and register specialized agents for routing
    manager = ManagerAgent(
        name="Manager",
        description="Manages task orchestration and agent assignment.",
        agents=[developer, testing_agent, security_agent]
    )

    print("\nDemonstrating enhanced task assignment and routing...")
    complex_task = Task(
        task_id="complex-1",
        description="Perform a comprehensive vulnerability scan and security audit on the user authentication module."
    )
    assigned_agent = manager.assign_task(complex_task)
    print(f"Task '{complex_task.description}' was routed to agent: {assigned_agent.name if assigned_agent else 'None'}")

    print("\nDemonstrating CommunicationHub and LangChain Runnable orchestration...")
    comm_hub = CommunicationHub()

    async def route_task_to_agent(inputs):
        # Simulate routing logic using the CommunicationHub
        task_desc = inputs.get("description", "")
        await comm_hub.send_message(TaskMessage(sender="Manager", recipient="Developer", task=task1))
        return f"Task '{task_desc}' routed to Developer via CommunicationHub."

    runnable_workflow = RunnableLambda(route_task_to_agent)
    
    # Using asyncio.run to execute the async runnable workflow
    import asyncio
    workflow_result = asyncio.run(runnable_workflow.ainvoke({"description": task1.description}))
    print(workflow_result)

    print("\nDemonstrating basic agent communication...")
    task_message = TaskMessage(sender="Manager", recipient="Developer", task=task1)
    manager.send_message(developer, task_message)
    
    print("Processing inbox for Manager...")
    manager.process_inbox()
    print("Processing inbox for Developer...")
    developer.process_inbox()

    # Orchestrate the tasks and demonstrate LLM reasoning integration
    print("\nOrchestrating tasks...")
    manager.orchestrate_task(sample_tasks)

    print("\nExecuting sample task with LLM reasoning and enhanced developer capabilities...")
    result = developer.implement_code(task1.description, tech_stack=tech_stack)
    print(f"LLM-generated implementation output for task '{task1.description}':")
    print(result)

    # Demonstrate TestingAgent
    print("\nGenerating test cases for the authentication module...")
    # In a real scenario, 'result' would contain the code generated by a DeveloperAgent
    # For demonstration, we use a placeholder code snippet.
    placeholder_code = """
def authenticate_user(username, password):
    # Placeholder for authentication logic
    if username == "admin" and password == "password123":
        return True
    return False
"""
    test_cases = testing_agent.generate_test_cases(placeholder_code)
    print("Generated test cases:")
    print(test_cases)

    # Demonstrate Feedback Loop: Bug Reporting and Correction
    print("\nDemonstrating feedback loop (Testing Agent reporting bug to Manager/Developer)...")
    bug_report = testing_agent.report_bug(
        to="Manager",
        failing_test_case="test_authenticate_user_invalid",
        failure_output="AssertionError: Expected False for invalid credentials, got True."
    )
    print(f"Bug report generated and sent: {bug_report}")

    print("Manager processing inbox and routing bug correction to Developer...")
    manager.process_inbox()
    print("Developer processing inbox to fix bug...")
    developer.process_inbox()

    print("Re-verifying corrected code with Testing Agent...")
    reverification_result = testing_agent.execute_test_case("test_authenticate_user_invalid")
    print(f"Re-verification result: {reverification_result}")

    # Demonstrate SecurityAgent
    print("\nScanning code for vulnerabilities...")
    scan_results = security_agent.scan_for_vulnerabilities(placeholder_code)
    print("Security scan results:")
    print(scan_results)

    # Demonstrate Security Feedback Loop: Vulnerability Reporting and Correction
    print("\nDemonstrating security feedback loop (Security Agent reporting vulnerability to Manager/Developer)...")
    security_report = security_agent.report_vulnerability(
        to="Manager",
        vulnerability_description="Potential hardcoded credentials found in authenticate_user.",
        recommendation="Use environment variables or secure vault for credentials."
    )
    print(f"Security report generated and sent: {security_report}")

    print("Manager processing inbox and routing security correction to Developer...")
    manager.process_inbox()
    print("Developer processing inbox to fix security issue...")
    developer.process_inbox()

    print("Security Agent reporting vulnerability to Manager...")
    security_report = security_agent.report_vulnerability(
        to="Manager",
        vulnerability_description="Potential hardcoded credentials found in authenticate_user.",
        recommendation="Use environment variables or secure vault for credentials."
    )
    print(f"Security report generated and sent: {security_report}")

    print("Manager processing inbox and routing security correction to Developer...")
    manager.process_inbox()
    print("Developer processing inbox to fix security issue...")
    developer.process_inbox()

    print("Re-scanning corrected code with Security Agent...")
    rescan_results = security_agent.scan_for_vulnerabilities(placeholder_code)
    print(f"Re-scan results: {rescan_results}")

    print("Task orchestration complete.")

if __name__ == "__main__":
    logger = get_logger("AgentVerseMain")
    logger.info("AgentVerse starting...")
    try:
        main()
        logger.info("AgentVerse shutdown successfully.")
    except Exception:
        logger.exception("An unhandled exception occurred during execution.")
        raise
