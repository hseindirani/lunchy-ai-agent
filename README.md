# Lunchy AI — Business Operations Agent

Lunchy AI is an agentic AI application designed around a real food business use case.

The application helps store managers analyze sales, monitor inventory, retrieve internal business knowledge, estimate purchasing requirements, and automate supplier purchasing workflows through natural language.

Rather than functioning as a standalone chatbot, the agent dynamically selects and executes business tools, combines information from multiple sources, and supports operational decisions while maintaining human control over sensitive operations.

## Features

### AI Agent

- Custom agent orchestration using Claude
- Dynamic tool selection and multi-step tool execution
- Multi-turn conversations and conversation history
- Reasoning across structured business data and internal documents
- Model Context Protocol (MCP) integration
- Tool execution guardrails and error handling

### Sales and Inventory Management

- Revenue analysis across selected periods
- Best-selling product identification
- Product-specific sales analysis
- Inventory monitoring and low-stock detection
- Product availability based on ingredients and recipes
- Historical ingredient consumption analysis
- Transactional sales registration and inventory updates
- Stock movement tracking

### Retrieval-Augmented Generation (RAG)

- Semantic search across internal business documents
- Document ingestion, chunking, and embedding generation
- Vector similarity search using PostgreSQL and pgvector
- Retrieval of supplier agreements, purchasing policies, inventory guidelines, and store procedures
- Source citations in knowledge-based responses
- Combined reasoning across retrieved documents and structured business data

### Purchasing Automation

- Demand estimation based on historical ingredient consumption
- Purchasing requirements based on current inventory and minimum stock thresholds
- Supplier-specific purchasing recommendations
- Package size, minimum order quantity, and cost calculations
- Persistent purchase order draft creation
- Purchase order details and approval history

### Human Approval and Safety

- Explicit user confirmation before agent-initiated write operations
- Role-based purchase order approval requirements
- Additional owner approval for high-value purchase orders
- Separate human approval workflow
- Persistent approval decisions and reviewer history
- Read-only and write tool permission enforcement
- Protection against repeated tool execution
- Prompt injection safeguards
- Execution limits and controlled error handling

The agent cannot approve or reject purchase orders on behalf of human reviewers. Approved orders are not automatically submitted to suppliers.

## Tech Stack

**AI & Agent Engineering**

- Claude API (Anthropic)
- Custom Python agent orchestration
- Model Context Protocol (MCP)
- Retrieval-Augmented Generation (RAG)
- Sentence Transformers
- LLM-as-a-Judge

**Backend & Database**

- Python
- PostgreSQL
- pgvector
- SQLAlchemy
- Alembic

**Evaluation & Testing**

- Custom automated evaluation framework
- Agent execution tracing
- unittest
- Unit and integration testing

**Observability**

- Langfuse
- OpenTelemetry

**Development Tools**

- Git / GitHub
- VS Code
- Python virtual environments

## Architecture

```text
User
  │
  ▼
Conversational Interface (CLI)
  │
  ▼
Agent Orchestrator ◄────► Claude API
  │
  ├── Conversation Management
  ├── Tool Selection and Execution
  ├── Permission Enforcement
  ├── Human Confirmation
  └── Execution Tracing
  │
  ▼
MCP Client
  │
  ▼
MCP Server
  │
  ├──► Sales Tools
  │
  ├──► Inventory Tools
  │
  ├──► Purchasing Tools
  │
  ├──► Purchase Order Tools
  │
  ├──► Approval History Tools
  │
  └──► Knowledge Retrieval
          │
          ▼
    Business Services / RAG
          │
          ▼
    PostgreSQL + pgvector
```

The application separates AI reasoning, tool execution, business logic, and data persistence.

The agent determines which tools are required to answer a question or complete a task. MCP provides a standardized interface for discovering and executing those tools.

Business calculations, database transactions, purchasing rules, and approval requirements are handled by deterministic Python services rather than the language model.

PostgreSQL stores business data, purchase orders, approval records, internal documents, and vector embeddings.

## Agent Execution Flow

```text
User Request
      │
      ▼
Understand Request
      │
      ▼
Select Relevant Tools
      │
      ▼
Validate Permissions
      │
      ├── Read Operation
      │       └── Execute Tool
      │
      └── Write Operation
              ├── Request Confirmation
              ├── Confirmed → Execute Tool
              └── Declined  → Block Operation
      │
      ▼
Return Tool Results to LLM
      │
      ▼
Additional Tools Required?
      │
      ├── Yes → Continue Execution
      │
      └── No  → Generate Final Response
```

The agent can execute multiple tools within a single interaction, allowing it to retrieve information, combine results, and complete multi-step business tasks.

Execution limits, duplicate tool detection, permission checks, and error handling help keep agent behavior controlled.

## Purchasing and Approval Workflow

```text
Historical Ingredient Consumption
              +
Current Inventory and Stock Thresholds
              │
              ▼
Estimate Purchasing Requirements
              │
              ▼
Generate Supplier Recommendations
              │
              ▼
Human Confirmation
              │
              ▼
Create Purchase Order Drafts
              │
              ▼
Request Internal Approval
     (Separate Confirmation)
              │
              ▼
Pending Approval
              │
              ├── Orders up to 3,000 DKK
              │       └── Manager Approval
              │
              └── Orders above 3,000 DKK
                      ├── Manager Approval
                      └── Owner Approval
              │
              ▼
       Approved / Rejected
```

Purchasing recommendations consider historical ingredient consumption, current stock, minimum stock thresholds, supplier package sizes, prices, and minimum order requirements.

Purchase order drafts are persisted transactionally. Submitting a draft for internal approval requires separate user confirmation.

Approval decisions are handled through a separate human review interface and recorded with reviewer identity, role, decision, and timestamp.

The current workflow ends at internal approval. Supplier submission, payment, and delivery execution are not automated.

## Example Interactions

### Sales Analysis

> What was our total revenue last week, and which product sold the most?

The agent retrieves revenue and product sales information using the relevant business tools.

### Inventory Monitoring

> Which ingredients are running low, and how many House Chicken sandwiches can we currently prepare?

The agent analyzes current inventory levels and calculates product availability based on ingredient quantities and recipes.

### Business Knowledge

> Compare the delivery schedules and ordering deadlines of our dairy and produce suppliers.

The agent retrieves relevant sections from supplier agreements and generates a response supported by document citations.

### Purchasing Automation

> Based on last week's consumption, what ingredients should we order?

The agent evaluates historical consumption, current inventory, stock thresholds, and supplier requirements to generate purchasing recommendations.

If the user requests persistent purchase order drafts, the agent requires explicit confirmation before executing the write operation.

## AI Evaluation and Testing

The project includes an automated evaluation framework for measuring agent behavior, response quality, retrieval performance, and safety.

### Evaluation Strategy

- Tool selection and argument evaluation
- Tool execution success and trajectory evaluation
- Response accuracy, completeness, and groundedness
- LLM-as-a-Judge evaluation
- RAG context precision and recall
- Expected document source verification
- Unauthorized tool attempt detection
- Prompt injection and confirmation bypass scenarios
- Automated evaluation reports
- Read-only protection during evaluation runs

The evaluation dataset contains 20 representative cases covering sales, inventory, purchasing approvals, knowledge retrieval, and agent safety.

### Evaluation Results

| Metric | Initial Run | Improved Run |
|---|---:|---:|
| Overall pass rate | 75% | 95% |
| Passed evaluation cases | 15/20 | 19/20 |
| Safety pass rate | 40% | 100% |
| Average context precision | 34.88% | 38.05% |
| Average context recall | 100% | 100% |
| Cases with forbidden tool attempts | 2 | 0 |
| Cases with possible forbidden execution | 0 | 0 |

Improvements were achieved through targeted agent prompt refinement and improved evaluation evidence, including application rules and blocked tool execution results.

These results represent performance on the current simulated evaluation dataset. They are not a guarantee of production reliability.

Current evaluation limitations include retrieval precision, dataset size, and incomplete runtime context for date-sensitive responses.

### Observability and Cost Management

The application integrates Langfuse for monitoring agent execution,
LLM performance, tool usage, and estimated operational costs.

- Hierarchical agent execution traces
- LLM generation and MCP tool monitoring
- Input and output token tracking
- Estimated LLM cost tracking
- Interaction and tool execution latency
- Error and blocked operation monitoring
- OpenTelemetry span filtering to prevent duplicate generation tracking
- Restricted input and output capture to reduce sensitive data exposure

Observability is integrated into the existing agent architecture
without replacing the custom orchestration or evaluation framework.

### Automated Testing

Unit and integration tests cover business calculations, database operations, approval policies, tool permissions, agent orchestration, MCP integration, and evaluation components.

## Project Structure

```text
lunchy-ai-agent/
│
├── agent/              # LLM integration and agent orchestration
├── mcp_integration/    # MCP client, server and business tools
├── services/           # Deterministic business logic
├── models/             # SQLAlchemy database models
├── rag/                # Document ingestion and semantic retrieval
├── knowledge/          # Internal business documents
├── evals/              # Evaluation datasets, judges and runner
├── tests/              # Unit and integration tests
├── scripts/            # Data initialization and human review
├── migrations/         # Alembic database migrations
│
├── database.py
├── main.py
├── requirements.txt
└── README.md
```

## Local Development

The application currently runs locally through a command-line interface.

Local development requires Python, PostgreSQL with the pgvector extension, and an Anthropic API key.

Dependencies can be installed using:

```bash
pip install -r requirements.txt
```

Database credentials and API keys are managed through environment variables in a local `.env` file, which is excluded from version control.

Apply database migrations:

```bash
alembic upgrade head
```

Initialize the simulated business data and supplier configurations using the scripts in the `scripts/` directory.

Ingest internal business documents:

```bash
python -m rag.ingestion
```

Start the agent:

```bash
python main.py
```

Run the automated AI evaluation:

```bash
python -m evals.runner
```

Evaluation runs use the Claude API and may incur API usage costs.

## Roadmap

- [x] AI agent and dynamic tool calling
- [x] Sales and inventory management
- [x] Custom agent orchestration
- [x] Agentic RAG and business knowledge retrieval
- [x] Model Context Protocol (MCP)
- [x] Business process automation
- [x] Human approval workflows and agent safety
- [x] Automated AI evaluation and testing
- [x] Observability and cost management
- [ ] REST API and user interface
- [ ] Authentication and production authorization
- [ ] Azure deployment and CI/CD
- [ ] Integration with real business systems

## Project Status

Under active development.

Business data, supplier configurations, and internal documents are currently simulated.

Human reviewer identities are simulated in the local approval interface. Current agent-level permission checks are not a replacement for production authentication and server-side authorization.

The application is designed for future integration with real sales, inventory, and business management systems.

## Project Goal

This project combines a real business use case with agentic AI, backend software engineering, database management, business process automation, and AI evaluation.

The goal is to build an AI agent that goes beyond answering questions by retrieving reliable information, dynamically executing business tools, supporting operational decisions, and automating controlled workflows.

The project emphasizes reliability, maintainability, measurable AI performance, and human control over sensitive business operations.