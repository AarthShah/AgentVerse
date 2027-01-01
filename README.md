# AgentVerse

AgentVerse is an AI-powered platform where specialized agents collaboratively develop software applications. It aims to automate the complete software development lifecycle by having agents for management, research, development, testing, and security work together.

## Vision
Our long-term vision for AgentVerse is to achieve fully automated software development. We aim to create an environment where specialized agents, covering all phases of the software development lifecycle—management, research, development, testing, and security—collaborate seamlessly. By working together in a synchronized ecosystem, these agents handle complex workflows, requirements analysis, code generation, testing, and vulnerability remediation to build, test, and secure applications with minimal human intervention.

## Features
- **Collaborative Agent Development:** Specialized agents work together to build software applications.
- **Automated SDLC:** Covers the complete software development lifecycle from requirements to testing and security.
- **Specialized Agent Roles:** Dedicated agents for management, research, development, testing, and security.
- **LangChain Integration:** Utilizes LangChain for robust orchestration and workflow composition.
- **Docker Containerization:** Easily package and deploy applications in a consistent containerized environment.

Tech stack: Python, LangChain, OpenAI API, Docker

## Getting Started
To set up and run AgentVerse, ensure you have Docker installed on your system and possess a valid OpenAI API key.

### Prerequisites
- Docker (refer to the `Dockerfile` for containerization details)
- OpenAI API Key configured in your environment or a `.env` file

### Running the Application
To start a new AgentVerse project with initial requirements, invoke the CLI as follows:
```bash
python -m agentverse.cli --name MyApp --requirements "flask,sqlalchemy"
```

For more detailed setup and configuration instructions, please refer to the `Dockerfile` and setup scripts provided in the repository.

### Generated Project Layout
When you run the CLI, it generates a project directory structure containing initial configuration files, requirements, and source code setup for your new application.

## Agent Architecture & Registry
AgentVerse features a modular agent architecture built upon a robust `Agent` base class and managed centrally via the `AgentRegistry`.

### LangChain Integration
Agents are integrated with LangChain for orchestration, utilizing the `Runnable` interface. This allows agents to be composed into complex workflows, enabling seamless task execution, state management, and chaining of agent operations. By leveraging `Runnable`, AgentVerse agents can be easily integrated into larger LangChain-based pipelines.

## Testing Agent
The TestingAgent is responsible for generating test cases for code produced by the DeveloperAgent. It ensures code quality and functionality by creating a suite of tests.

## Docker Deployment
To package the AgentVerse application into a Docker image and run it as a container, follow these steps:

1.  **Build the Docker image:**
    Navigate to the root directory of the project and run the following command:
    ```bash
    docker build -t agentverse-app .
    ```
    This command builds the Docker image using the `Dockerfile` in the current directory and tags it as `agentverse-app`.

2.  **Run the Docker container:**
    After building the image, you can run a container from it. It's recommended to mount your environment file (`.env`) to configure the application within the container.
    ```bash
    docker run -d --env-file .env -p 8080:8080 agentverse-app
    ```
    This command runs the container in detached mode (`-d`), mounts the `.env` file for environment variables, and maps port 8080 on your host to port 8080 in the container.

These commands allow for easy deployment and testing of the AgentVerse application in a consistent, containerized environment.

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
Implement Basic CI Workflow (Linting and Testing): Set up a GitHub Actions workflow to automatically run linters and tests on code changes.


## Do this now
Add a README section describing the CI workflow. This section will explain how to trigger the CI pipeline, what checks are performed (linting and testing), and how to interpret the results. This improves developer understanding and onboarding.

## CI Workflow
AgentVerse utilizes GitHub Actions to automate linting and testing for every code change. This ensures code quality and adherence to project standards.

### Triggering the CI Pipeline
The CI pipeline is automatically triggered on every push to the repository and when a pull request is opened.

### Checks Performed
The workflow performs the following checks:
1.  **Linting:** Code is checked for style and potential errors using linters.
2.  **Testing:** All unit tests are executed to ensure code functionality and prevent regressions.

### Interpreting Results
Upon completion, the GitHub Actions tab in your repository will display the status of the workflow. Green checks indicate success, while red crosses indicate failures. Detailed logs are available for each step to help diagnose any issues.

## License
This project is licensed under the MIT License - see the LICENSE file for details.

## Contributing
We welcome contributions to AgentVerse! To contribute, please follow these guidelines:
1. Fork the repository and create your feature branch from `main`.
2. Ensure you follow the project's coding standards and style guidelines.
3. Run existing tests and add new tests for any new features or bug fixes.
4. Submit a pull request detailing your changes and describing the problem or feature being addressed.

## Contact & Support
If you have any questions, encounter issues, or wish to contribute ideas, please reach out by opening an issue on our GitHub issue tracker or participating in our community discussions.
