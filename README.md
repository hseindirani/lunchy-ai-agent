# Lunchy AI — Business Operations Agent

An AI-powered business operations agent designed to support Lunchy's daily operations through natural language, dynamic tool calling, business data analysis, knowledge retrieval, and intelligent workflow automation.

## Current Features

- Custom AI agent orchestration with Claude.
- Dynamic tool selection and multi-turn conversations.
- Sales analysis and inventory monitoring.
- Transactional sales and inventory management.
- Retrieval-augmented generation (RAG) using pgvector.
- Combined reasoning across structured business data and internal documents.
- MCP-based tool discovery and execution.
- Demand estimation and supplier purchasing recommendations.
- Automated purchase order draft creation with human confirmation.
- Tool permission enforcement, execution guardrails, and error handling.
- Automated unit and integration tests.

## Architecture

The application separates AI orchestration from business logic, data access, and tool execution.

- **Agent:** LLM integration, conversation management, tool orchestration, and permission enforcement.
- **MCP:** Standardized discovery and execution of business tools.
- **Services:** Deterministic business logic for sales, inventory, and purchasing.
- **RAG:** Semantic knowledge retrieval and document ingestion.
- **Database:** Persistent business data and vector embeddings.
- **Tests:** Automated validation of business logic, agent behavior, and MCP integration.

## Purchasing Automation

The agent can analyze historical ingredient consumption, evaluate current inventory, estimate purchasing requirements, and generate supplier-specific recommendations based on package sizes, prices, and minimum order requirements.

Purchase order drafts are persisted transactionally and require explicit user confirmation through the agent. Supplier orders are not automatically approved or submitted.

## Tech Stack

- Python
- Claude API (Anthropic)
- Model Context Protocol (MCP)
- PostgreSQL & pgvector
- SQLAlchemy & Alembic
- Sentence Transformers
- unittest

## Roadmap

- [x] AI agent and tool calling
- [x] Sales and inventory management
- [x] Agent orchestration
- [x] Agentic RAG
- [x] Model Context Protocol (MCP)
- [x] Business process automation
- [ ] Human approval and security
- [ ] Comprehensive evaluation and testing
- [ ] Observability and cost management
- [ ] REST API and user interface
- [ ] Azure deployment and CI/CD

## Project Status

Under active development. Business data, supplier configurations, and internal documents are currently simulated. The project is designed for future integration with real business systems.