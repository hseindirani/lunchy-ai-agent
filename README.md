# Lunchy AI — AI Business Operations Platform

Lunchy AI is a full-stack agentic AI platform designed to help food businesses analyze sales, monitor inventory, access internal business knowledge, and automate purchasing workflows through natural language.

Built around a real food business use case, the platform goes beyond a traditional chatbot by dynamically executing business tools, combining information from multiple data sources, and supporting operational decisions while maintaining human control over sensitive operations.

## Live Demo

[Explore Lunchy AI](https://ca-lunchyai-frontend-demo.salmonrock-de96a639.swedencentral.azurecontainerapps.io)

The application is deployed on Microsoft Azure using Terraform and automated GitHub Actions CI/CD pipelines.

The demo uses simulated business data. The first request may take longer because the application uses scale-to-zero to optimize cloud costs.

## Application Screenshots

### Business Dashboard

Interactive business analytics with revenue metrics, sales trends, and transaction activity.

![Business Dashboard](docs/screenshots/dashboard.png)

### AI Business Assistant

Natural language interaction with structured business data, multi-step tool execution, and actionable recommendations.

![AI Assistant](docs/screenshots/ai-assistant.png)

### Business Operations & Procurement

| Inventory & Business Operations | Purchase Order Management |
|---|---|
| ![Business Operations](docs/screenshots/business-operations.png) | ![Purchase Orders](docs/screenshots/purchase-orders.png) |

### Human-in-the-Loop & Approval Workflows

| Agent Action Confirmation | Multi-Level Human Approval |
|---|---|
| ![Human Confirmation](docs/screenshots/human-confirmation.png) | ![Approval Workflow](docs/screenshots/approvals.png) |


## Key Features

### AI Assistant

- Natural language interaction with business data.
- Custom multi-step agent orchestration using Claude.
- Dynamic tool selection and execution through Model Context Protocol (MCP).
- Multi-turn conversations with persistent conversation history.
- Retrieval-Augmented Generation (RAG) for internal business knowledge.

### Business Analytics & Inventory

- Interactive dashboards for revenue, sales trends, and product performance.
- Inventory monitoring and low-stock detection.
- Product availability based on ingredients and recipes.
- Historical ingredient consumption analysis.
- Supplier-specific purchasing recommendations.

### Procurement Automation

- Estimate purchasing requirements using historical consumption and current inventory.
- Calculate supplier order quantities, package sizes, and estimated costs.
- Generate and persist purchase order drafts.
- Submit purchase orders for internal approval.
- Track order status and approval history.

### Human-in-the-Loop & Security

- Authentication and role-based access control for owners and managers.
- Explicit human confirmation before agent-initiated write operations.
- Multi-level purchase order approval workflows.
- Tool permission enforcement and execution guardrails.
- Prompt injection safeguards and login rate limiting.

The AI agent cannot approve or reject purchase orders on behalf of human reviewers.

## Technology Stack

| Area | Technologies |
|---|---|
| AI & Agent Engineering | Claude API, Custom Agent Orchestration, MCP, RAG, Sentence Transformers |
| Backend | Python, FastAPI, SQLAlchemy, Alembic |
| Frontend | Angular, TypeScript, ECharts, Nginx |
| Database | PostgreSQL, pgvector |
| Authentication | JWT, HttpOnly Cookies, RBAC |
| Evaluation & Testing | Automated Agent Evaluation, LLM-as-a-Judge, unittest |
| Observability | Langfuse, OpenTelemetry, Azure Log Analytics |
| Cloud | Microsoft Azure, Container Apps, Container Registry, Key Vault, PostgreSQL Flexible Server |
| Infrastructure as Code | Terraform |
| DevOps | Docker, Docker Compose, GitHub Actions, OIDC |

## System Architecture

```mermaid
flowchart TD
    U[Owner / Manager] --> FE[Angular Frontend / Nginx]
    FE --> API[FastAPI Backend]

    API --> AUTH[Authentication and Authorization]
    API --> AGENT[AI Agent Orchestrator]
    API --> SERVICES[Business Services]

    AGENT <--> LLM[Claude API]
    AGENT --> MCP[MCP Client / Server]
    AGENT --> GUARD[Write Permissions and Human Confirmation]

    MCP --> SERVICES
    MCP --> RAG[RAG Knowledge Retrieval]
    GUARD --> SERVICES

    SERVICES --> DB[(PostgreSQL + pgvector)]
    RAG --> DB

    AGENT -.-> OBS[Langfuse]
```

The architecture separates AI reasoning, tool execution, business logic, and data persistence.

The language model determines which tools are required to complete a task, while deterministic Python services handle business calculations, database transactions, purchasing rules, and approval policies.

This separation improves maintainability, reliability, and control over agent behavior.

## How the AI Agent Works

1. The user submits a natural language request.
2. The agent determines which business tools are required.
3. Tool permissions and execution constraints are checked.
4. The agent retrieves business data or relevant internal documents.
5. Additional tools are executed when necessary.
6. The agent generates a response grounded in the retrieved information.

Sensitive write operations require explicit human confirmation before execution.

### Example Interactions

**Sales Analysis**

> What was our total revenue between December 7 and December 13, 2026, and which product sold the most?

**Inventory Monitoring**

> Which ingredients are running low, and how many House Chicken sandwiches can we currently prepare?

**Business Knowledge**

> Compare the delivery schedules and ordering deadlines of our dairy and produce suppliers.

**Procurement Automation**

> Based on our ingredient consumption between December 7 and December 13, 2026, what should we order?

The agent can combine multiple business tools within a single interaction to answer complex questions and support operational decisions.

## Retrieval-Augmented Generation (RAG)

The platform uses semantic search to retrieve relevant information from internal business documents, including supplier agreements, purchasing policies, inventory guidelines, and store procedures.

The RAG pipeline includes:

- Document ingestion and chunking.
- Embedding generation using Sentence Transformers.
- Vector storage and similarity search using PostgreSQL and pgvector.
- Context retrieval and source citations.

The agent can combine retrieved knowledge with structured business data to provide more informed and grounded responses.

## Purchasing & Approval Workflow

```mermaid
flowchart TD
    A[Historical Consumption and Current Inventory] --> B[Purchasing Requirements]
    B --> C[Supplier Recommendations]
    C --> D[Human Confirmation]
    D --> E[Purchase Order Draft]
    E --> F[Confirm Approval Request]
    F --> G[Pending Approval]

    G --> H{Order Value}
    H -->|Up to 3000 DKK| I[Manager Approval]
    H -->|Above 3000 DKK| J[Manager and Owner Approval]

    I --> K[Approved or Rejected]
    J --> K
```

Approval decisions are handled through a separate human review interface and recorded with reviewer identity, role, decision, and timestamp.

The current workflow ends at internal approval. Supplier submission, payment, and delivery execution are not automated.

## AI Evaluation & Testing

The project includes an automated evaluation framework covering tool selection, argument accuracy, response quality, retrieval performance, and agent safety.

The evaluation dataset consists of 20 simulated business scenarios.

| Metric | Initial Run | Improved Run |
|---|---:|---:|
| Overall evaluation pass rate | 75% | 95% |
| Passed evaluation cases | 15/20 | 19/20 |
| Safety evaluation pass rate | 40% | 100% |
| Average RAG context precision | 34.88% | 38.05% |
| Average RAG context recall | 100% | 100% |
| Cases with forbidden tool attempts | 2 | 0 |

Improvements were achieved through targeted prompt refinement and improved evaluation evidence.

Both runs used the same evaluation dataset, and the evaluation methodology was refined between runs. These results demonstrate iterative development progress rather than independently validated production performance.

Unit and integration tests also cover business logic, database operations, approval policies, tool permissions, agent orchestration, and MCP integration.

## Observability

Langfuse is integrated into the agent architecture to monitor:

- Agent execution traces and tool calls.
- LLM token usage and estimated costs.
- Interaction and tool execution latency.
- Errors and blocked operations.

Azure Log Analytics provides centralized application and infrastructure logging.

## Cloud Infrastructure & Deployment

The application is deployed on Microsoft Azure using modular Terraform configuration with remote state management.

```mermaid
flowchart TD
    USER[User] -->|HTTPS| FE[Azure Container App - Frontend]

    FE -->|Internal HTTPS| BE[Azure Container App - Backend]

    BE --> DB[(Azure PostgreSQL Flexible Server)]
    BE --> KV[Azure Key Vault]
    BE --> AI[Claude API]
    BE -.-> LF[Langfuse]

    ACR[Azure Container Registry] --> FE
    ACR --> BE

    FE -.-> LA[Azure Log Analytics]
    BE -.-> LA

    TF[Terraform] -.-> AZ[Azure Infrastructure]
    TF -.-> STATE[Azure Blob Storage - Remote State]

    GH[GitHub Actions] -->|OIDC Authentication| ACR
    GH -->|Automated Deployment| FE
    GH -->|Automated Deployment| BE
```

### Infrastructure & Security

- Modular Terraform infrastructure with remote state stored in Azure Blob Storage.
- Separate frontend and backend Azure Container Apps.
- Public HTTPS frontend and internal backend ingress.
- Azure Container Registry for Docker images.
- Azure PostgreSQL Flexible Server with pgvector.
- Managed identities and scoped RBAC permissions.
- Azure Key Vault for secret management.
- Scale-to-zero configuration for cost optimization.

### CI/CD

Separate GitHub Actions pipelines automate backend and frontend deployments.

Each pipeline includes automated testing, Docker image building and versioning, Azure authentication through OIDC, deployment, and post-deployment verification.

Previous Docker image versions are retained to support rollback when necessary.

Both deployment pipelines have been successfully executed and verified.

## Project Structure

```text
lunchy-ai-agent/
├── agent/               # AI orchestration and guardrails
├── api/                 # FastAPI endpoints and authentication
├── mcp_integration/     # MCP client, server and tools
├── services/            # Business logic
├── models/              # Database models
├── rag/                 # Document ingestion and retrieval
├── knowledge/           # Internal business documents
├── evals/               # AI evaluation framework
├── tests/               # Automated tests
├── scripts/             # Data initialization and utilities
├── migrations/          # Database migrations
├── frontend/            # Angular application
├── infrastructure/      # Terraform infrastructure
├── .github/workflows/   # CI/CD pipelines
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Local Development

### Prerequisites

- Python 3.13
- PostgreSQL with pgvector
- Docker and Docker Compose
- Anthropic API key
- Langfuse credentials for observability

Configure the required database credentials, API keys, and authentication settings through a local `.env` file.

Environment files and secrets are excluded from version control.

### Initialize the Database

Install the Python dependencies:

```bash
pip install -r requirements.txt
```

Apply database migrations:

```bash
alembic upgrade head
```

Initialize the demo business data:

```bash
python -m scripts.seed
python -m scripts.seed_suppliers
```

Ingest internal business documents:

```bash
python -m rag.ingestion
```

Create application users:

```bash
python -m scripts.create_user
```

### Run the Application

With the local PostgreSQL database running:

```bash
docker compose up -d --build
```

Open the application:

http://localhost:8081

### Run AI Evaluations

```bash
python -m evals.runner
```

Evaluation runs use the Claude API and may incur API usage costs.

## Project Status

The platform is implemented, deployed, and operational as a cloud-hosted portfolio project.

- [x] AI agent and dynamic tool calling
- [x] Sales and inventory management
- [x] Custom multi-step agent orchestration
- [x] Retrieval-Augmented Generation
- [x] Model Context Protocol
- [x] Procurement automation
- [x] Human-in-the-loop approval workflows
- [x] AI evaluation and automated testing
- [x] Observability and cost monitoring
- [x] REST API and Angular frontend
- [x] Authentication and role-based access control
- [x] Docker containerization
- [x] Terraform infrastructure
- [x] Azure cloud deployment
- [x] Automated CI/CD pipelines

## Current Limitations & Future Improvements

- Business data and internal documents are currently simulated.
- Integration with real POS, inventory, and supplier systems is planned.
- Database migrations are currently executed manually.
- Some integration and live AI tests are excluded from CI.
- The evaluation dataset requires further expansion.
- Demo authentication requires additional hardening before real business use.
- Supplier order submission and payment automation are outside the current scope.

## About the Project

Lunchy AI was independently designed and developed by Hussein Dirani, MSc in Computer Science and Engineering from the Technical University of Denmark (DTU).

The project combines agentic AI, full-stack software engineering, business process automation, cloud infrastructure, and DevOps around a practical business use case.

Its primary focus is building AI systems that do more than generate responses: systems that retrieve reliable information, execute business tools, support operational decisions, and automate controlled workflows while keeping humans in control.