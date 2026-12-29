# Quickkart AI Agents on Databricks

A 45-day course, one hour a day, taught in Hindi. You build one project from start to finish: a support agent for Quickkart, a quick-commerce delivery app.

The agent answers from policy documents and order data, takes safe actions such as raising a refund request, remembers the customer, and runs as a monitored app.

## Who this is for

Data engineers moving into AI. You should already know Python, SQL and data engineering basics.

## What you need

- A Databricks workspace. Labs are planned to be tested on Free Edition first; some may need a paid workspace, which can add cloud costs.
- Git

## Architecture

```
Policy documents -> parse -> chunk -> AI Search -> RAG chain
Order tables (Delta, Unity Catalog) -> functions and Genie
Tools and MCP -> LangGraph agents -> supervisor
Evaluation and guardrails -> deployment -> chat app -> monitoring
```

## Repository structure

This is the planned layout. Folders fill up as the course progresses.

| Path | Contents |
|---|---|
| `data/` | Sample orders and policy documents |
| `notebooks/day01` to `day45` | Daily live-build notebooks |
| `src/agent/` | Agent code |
| `src/mcp/` | MCP server code |
| `pipelines/` | Lakeflow pipelines |
| `eval/` | Evaluation sets and scorers |
| `app/` | Chat app |
| `tests/` | Tests |
| `databricks.yml` | Deployment bundle |

## Course plan

| Module | Days | Focus | Milestone |
|---|---|---|---|
| 1. Foundations | 1–5 | Setup, LLMs, prompting, tracing, AI Functions | |
| 2. RAG | 6–17 | Parsing, chunking, search, retrieval quality | Policy bot |
| 3. Tools and agents | 18–26 | Tool calling, LangGraph, memory, human approval | Agent decides when to search |
| 4. MCP, Genie, multi-agent | 27–33 | MCP servers, Genie, supervisor | Multi-agent system |
| 5. Quality and safety | 34–37 | Evaluation, judges, guardrails, AI Gateway | |
| 6. Production and capstone | 38–45 | Deployment, CI/CD, monitoring, cost tuning | Capstone |

## Daily session format

- 5 min: recap and goal
- 15 min: concept
- 30 min: live build
- 10 min: break it, fix it, assignment

## Getting started

Start with Day 1: set up the workspace, Git, Unity Catalog and the repository, then load the sample orders and policies.
