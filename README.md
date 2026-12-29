# Project: AgentVerse
AgentVerse is an AI-powered platform where specialized agents collaboratively develop software applications. It aims to automate the complete software development lifecycle by having agents for management, research, development, testing, and security work together.
Tech stack: Python, LangChain, OpenAI API, Docker

## Getting Started
To start a new AgentVerse project with initial requirements, invoke the CLI as follows:
```bash
python -m agentverse.cli --name MyApp --requirements "flask,sqlalchemy"
```

### Generated Project Layout
When you run the CLI, it generates a project directory structure containing initial configuration files, requirements, and source code setup for your new application.

## Agent Architecture & Registry
AgentVerse features a modular agent architecture built upon a robust `Agent` base class and managed centrally via the `AgentRegistry`.

### LangChain Integration
Agents are integrated with LangChain for orchestration, utilizing the `Runnable` interface. This allows agents to be composed into complex workflows, enabling seamless task execution, state management, and chaining of agent operations. By leveraging `Runnable`, AgentVerse agents can be easily integrated into larger LangChain-based pipelines.

## Testing Agent
The TestingAgent is responsible for generating test cases for code produced by the DeveloperAgent. It ensures code quality and functionality by creating a suite of tests.

## Security Agent
The SecurityAgent performs vulnerability scans and checks code for common security issues to ensure secure application development. It includes a basic vulnerability detection feature that identifies common security issues such as hardcoded secrets, SQL injection patterns, and insecure deserialization.

## Security Feedback Loop
AgentVerse includes an automated security feedback loop for vulnerability remediation:
- **SecurityAgent**: Scans generated code for vulnerabilities and reports any identified security issues.
- **ManagerAgent**: Receives vulnerability reports from the `SecurityAgent` and coordinates the fixing process by dispatching tasks to the development team.
- **DeveloperAgent**: Receives the vulnerability details and code context to address and patch the reported security issues.

## Developer Agent
The DeveloperAgent has been enhanced to write more complete and functional code by directly incorporating technology stack suggestions and architectural insights provided by the ResearchAgent. This integration ensures that the generated code aligns with project requirements and best practices, thereby improving the overall quality and speed of the software development process within AgentVerse.

## Logging
AgentVerse features a built-in logging system to track agent actions, decisions, and errors. Developers can easily obtain a configured logger instance across modules by calling `agentverse.logging.get_logger(name)`.


## Today's goal
Develop Basic CLI for Project Initiation: Create a command-line interface to start a new AgentVerse project with initial requirements.


## Do this now
Add documentation for the CLI in docs/README.md under a new “CLI – Project Initiation” heading. Explain the command‑line options, the folder structure created, and how to customize the template later.

Rules: write production-quality code that fits the existing style, keep the change focused on this step only, update/add tests when it makes sense, do not touch unrelated files, do not add comments mentioning AI or assistants. For regex character classes in Python 3.14+, always escape hyphens or put them at the end (e.g. [\s.-] not [\s-.]).
