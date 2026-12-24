# Quickkart AI Agents on Databricks

A 45-day, hands-on course for data engineers moving into AI. You build one project from start to finish: a support agent for **Quickkart**, a quick-commerce delivery app.

The agent answers from policy documents and order data, takes safe actions such as raising a refund request, remembers the customer, and runs as a monitored app.

## Who this is for

Data engineers who already know Python, SQL and data engineering basics. These are not taught in the course.

- **Language:** Hindi
- **Format:** 1 hour daily (about 45 hours)
- **Platform:** Databricks

## Architecture

```mermaid
flowchart LR
    A[Policy documents] --> B[Parse and chunk] --> C[AI Search] --> D[RAG chain]
    E[Order tables<br/>Delta + Unity Catalog] --> F[Functions and Genie]
    D --> G[Tools and MCP]
    F --> G
    G --> H[LangGraph agents<br/>and supervisor]
    H --> I[Evaluation and guardrails] --> J[Deployment] --> K[Chat app] --> L[Monitoring]
```

## Curriculum

| Module | Days | Topics | Outcome |
|---|---|---|---|
| 1. Foundations | 1–5 | Setup, LLMs, prompting, MLflow Tracing, AI Functions | Traced LLM calls and enriched tickets |
| 2. RAG | 6–17 | Parsing, chunking, embeddings, AI Search, evaluation, reranking, access control | **Milestone 1:** policy bot |
| 3. Tools and agents | 18–26 | Tool calling, LangGraph, memory, human approval, agentic RAG | **Milestone 2:** agent decides when to search |
| 4. MCP, Genie and multi-agent | 27–33 | MCP servers, Genie, supervisor, Agent Bricks | **Milestone 3:** multi-agent system |
| 5. Quality and safety | 34–37 | Agent evaluation, LLM judges, guardrails, Unity AI Gateway | Tested and governed agent |
| 6. Production and capstone | 38–45 | Deployment, chat UI, bundles, CI/CD, monitoring, cost tuning | Live, monitored app |

## Each session

| Time | Activity |
|---|---|
| 5 min | Recap and goal |
| 15 min | Concept |
| 30 min | Live build |
| 10 min | Break it, fix it, assignment |

## Repository structure

```
.
├── data/              # Sample orders and policy documents
├── notebooks/         # day01 … day45
├── src/
│   ├── agent/         # Agent code
│   └── mcp/           # MCP server code
├── pipelines/         # Ingestion and index updates
├── eval/              # Evaluation sets and scorers
├── app/               # Chat app
├── tests/
├── databricks.yml     # Bundle configuration
└── README.md
```

## Getting started

1. Get a Databricks workspace. You can start with Databricks Free Edition.
2. Add this repository to your workspace as a Git folder.
3. Follow `notebooks/day01` to set up Unity Catalog and load the sample data.
4. Work through the days in order, because each one builds on the last.

## Cost and access

Some features may need a paid Databricks workspace. Cloud and workspace charges are separate from the course, so check quotas and feature availability before you begin.
