# MADA – MuleSoft AI Developer Assistant

## Overview

MADA (MuleSoft AI Developer Assistant) is an AI-powered development assistant designed to help MuleSoft developers understand, analyze, debug, design and develop MuleSoft applications.

MADA combines AI-powered reasoning with static code analysis, Mule project context understanding, runtime log analysis, requirement engineering and controlled implementation planning.

The project consists of an Eclipse-based plugin intended for Anypoint Studio integration and a Python-based AI backend.

The long-term goal is to provide an intelligent, developer-controlled MuleSoft development environment that supports the complete application development lifecycle.

## Vision

MADA aims to help MuleSoft developers:

- Read and understand existing MuleSoft projects.
- Identify potential errors, configuration issues and code-quality problems.
- Analyze Mule runtime logs and investigate possible root causes.
- Explain Mule flows, connectors, DataWeave and error handling.
- Understand application requirements written in natural language.
- Identify missing requirements and ask clarification questions.
- Propose API-led architecture and implementation plans.
- Generate Mule XML, RAML, DataWeave and configuration files after approval.
- Validate generated applications through Maven and MUnit.
- Maintain developer control over project modifications and deployment.

## Architecture

MADA is designed around specialized agents and a modular backend.

1. **Eclipse Plugin:** Developer-facing interface built using the Eclipse plugin development framework, with Anypoint Studio integration as the target environment.
2. **Python Backend:** Handles HTTP requests, provider configuration, application services and agent execution.
3. **AI Provider Layer:** Supports multiple AI providers, including local and cloud-based models.
4. **AI Orchestration:** Coordinates specialized agents to process developer requests.
5. **Static Analysis Agents:** Analyze Mule XML, flows, connectors, DataWeave and error handling.
6. **Runtime Debugging Agents:** Parse Mule runtime logs, identify findings and provide debugging recommendations.
7. **Requirement Analysis Agent:** Converts natural-language requirements into a structured, evidence-based requirement specification.
8. **Architecture Planning Agent:** Planned component for converting approved requirements into MuleSoft architecture and implementation blueprints.
9. **Controlled Tool Layer:** Planned capability for approval-based project changes, validation and testing.

### High-Level Architecture

```text
             MuleSoft Developer
                     |
                     v
          Eclipse / Anypoint Studio
                     |
                     v
              MADA Interface
                     |
                     v
             Python AI Backend
                     |
          AI Provider Integration
                     |
          +----------+-----------+
          |          |           |
          v          v           v
       Project    Runtime    Requirement
       Analysis   Debugging   Analysis
          |          |           |
          v          v           v
       Findings  Root Cause   Structured
       & Reports Recommendations Requirements
                                  |
                                  v
                         Architecture Planning
                              (Upcoming)
                                  |
                                  v
                         Approval-Based Generation
                              (Planned)
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Java | Eclipse plugin development |
| Eclipse PDE | Plugin development framework |
| SWT / JFace | Desktop user interface |
| Python 3.13 | AI backend |
| Python Standard Library | HTTP server and backend services |
| XML / ElementTree | Mule XML parsing |
| DataWeave | MuleSoft data transformation |
| Ollama | Local AI model integration |
| Groq | Cloud AI provider |
| Gemini | Cloud AI provider |
| Hugging Face | AI provider integration |
| Maven | Mule project build and validation |
| MUnit | Mule application testing |
| Git / GitHub | Version control |

## Current Features

### 1. AI Provider Integration

- Multiple AI provider support.
- Provider and model configuration.
- API-key-based cloud provider configuration.
- Local Ollama integration.
- Provider-specific output token limits.
- Provider response validation and error handling.

### 2. MuleSoft AI Chat

- Chat-based MuleSoft assistance.
- MuleSoft-specific system prompt.
- Beginner-friendly MuleSoft explanations.
- Conversation history management.
- Configurable AI provider and model.

### 3. Mule Project and XML Analysis

- Mule project scanning.
- Mule XML parsing.
- Flow and subflow analysis.
- Connector configuration analysis.
- DataWeave analysis.
- Error handling analysis.
- Cross-file reference analysis.
- Unified Mule project analysis.
- Markdown analysis report generation.
- AI-powered analysis explanations.

### 4. Evidence-Based Issue Detection

MADA identifies potential issues using project evidence and deterministic checks.

Current detection capabilities include:

- Mule XML parsing failures.
- Missing connector configuration references.
- Unknown flow-reference targets.
- Flows without execution steps.

Findings are reported as potential issues rather than automatically treating every warning as a confirmed runtime failure.

### 5. Mule Runtime Log Analysis

- Mule runtime log parsing.
- Support for multiple log formats.
- BOM handling.
- Stack trace grouping.
- Mule error-code identification.
- Exception identification.
- Sensitive-data redaction.
- AI-powered runtime log explanations.
- Intelligent debugging recommendations.

### 6. Requirement Analysis Agent

The Requirement Analysis Agent converts natural-language application requests into structured requirement specifications.

It identifies:

- Business objectives.
- Functional requirements.
- Non-functional requirements.
- Technical requirements.
- Integration requirements.
- Security requirements.
- Error-handling requirements.
- Source and target systems.
- Data formats.
- MuleSoft connector requirements.
- Processing requirements.
- Assumptions and constraints.
- Acceptance criteria.
- Missing information.
- Clarification questions.
- Evidence and confidence information.

The agent also performs deterministic completeness checks and identifies when requirements are not sufficiently clear for architecture planning.

**Important:** Requirement analysis is read-only. It does not create or modify MuleSoft project files.

## Backend API Endpoints

The Python backend currently provides the following HTTP endpoints:

| Endpoint | Purpose |
|---|---|
| `GET /health` | Backend health check |
| `GET /providers` | List supported AI providers |
| `GET /models` | Retrieve available models |
| `POST /config/provider` | Configure the active provider and model |
| `POST /chat` | Chat-based MuleSoft assistance |
| `GET /chat/history` | Retrieve conversation history |
| `POST /chat/clear` | Clear conversation history |
| `POST /analyze/xml` | Analyze Mule XML |
| `POST /analyze/ai` | Generate AI-powered analysis explanations |
| `POST /analyze/log` | Analyze Mule runtime logs |
| `POST /analyze/requirements` | Generate a structured requirement specification |

The backend runs locally on:

`http://127.0.0.1:8000`

## Running the Python Backend

Open PowerShell and navigate to the backend directory:

```powershell
cd C:\MADA\mada-mulesoft-ai-developer-assistant\ai-backend
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Start the backend:

```powershell
python -m app.stdlib_server
```

The server starts at:

`http://127.0.0.1:8000`

Check backend health:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/health"
```

Configure an AI provider through the provider configuration endpoint before using AI-powered functionality.

## Development Progress

| Phase | Feature | Status |
|---|---|---|
| 1 | Python backend and AI provider integration | Completed |
| 2 | Initial Eclipse plugin and chat interface | Implemented |
| 3 | Project scanning and project-aware analysis | Implemented |
| 4 | Mule XML and project static analysis | Completed |
| 5 | AI-powered project analysis explanations | Completed |
| 6 | Evidence-based issue detection | Completed |
| 7 | Mule runtime log analysis and debugging | Completed |
| 8 | Requirement Analysis Agent and clarification handling | Completed |
| 9 | Architecture Planning Agent | Upcoming |
| 10 | Approval-based Mule project generation | Planned |
| 11 | Maven and MUnit validation | Planned |
| 12 | Anypoint Platform integration | Planned |
| 13 | Final Eclipse plugin enhancements and integration | Planned |
| 14 | Full end-to-end validation | Planned |

## Testing

The Python backend includes unit tests, quality tests, provider integration tests and API-level validation.

Latest recorded backend test result:

**60/60 tests passed**

Requirement Analysis testing includes:

- Requirement specification validation.
- Clarification detection.
- JSON response parsing.
- Provider integration.
- Requirement quality checks.
- Missing information and evidence validation.

Testing is performed incrementally as backend features are developed.

## Development Principles

MADA follows these principles:

- Follow Mule 4 and MuleSoft development standards.
- Prefer official MuleSoft documentation for technical guidance.
- Clearly distinguish static warnings from confirmed runtime failures.
- Never fabricate project evidence or requirement details.
- Identify missing information instead of silently making assumptions.
- Protect credentials and sensitive project information.
- Keep AI provider integrations modular.
- Require developer approval before modifying project files.
- Maintain reviewable changes and appropriate backups.
- Require separate approval for deployment.
- Keep the architecture extensible for future agents and tools.

## Current Project Status

**Development stage:** Active backend development

**Latest completed milestone:** Requirement Analysis Agent

**Latest Git checkpoint:** `7f1bbb1`

**Commit message:** `Add evidence-based MuleSoft requirement analysis`

The Requirement Analysis Agent has been implemented, integrated into the Python backend and validated with the backend test suite.

The next development milestone is the Architecture Planning Agent.

The development workflow prioritizes completing the Python backend before finalizing the Eclipse plugin and conducting full end-to-end integration testing.

## Roadmap

### Upcoming: Architecture Planning Agent

Convert structured requirement specifications into MuleSoft architecture blueprints covering:

- API-led connectivity decisions.
- Experience, Process and System API responsibilities.
- Source and target connectivity.
- Mule flows and subflows.
- Connector configuration.
- DataWeave transformation strategy.
- Error handling and retry strategy.
- Security architecture.
- Architecture gaps and clarification questions.

### Future: Approval-Based Mule Project Generation

- Generate Mule XML and project structure.
- Generate RAML and API specifications.
- Generate DataWeave transformations.
- Generate connector configurations.
- Review proposed changes with the developer.
- Modify project files only after explicit approval.

### Future: Validation and Deployment

- Maven build validation.
- MUnit test generation and execution.
- Application validation.
- Anypoint Platform integration.
- Deployment only after explicit developer approval.

## Long-Term Goal

Build an intelligent MuleSoft development environment where developers can describe requirements in natural language, understand existing applications, troubleshoot runtime issues, plan API-led architectures and generate MuleSoft implementations through a transparent, evidence-based and developer-controlled workflow.
