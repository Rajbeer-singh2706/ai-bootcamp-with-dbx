# Quickkart AI Agents on Databricks

Code for the free 45-day YouTube course. We learn AI step by step and build one project: the **Quickkart AI Support Agent**. Quickkart is a sample grocery delivery app.

The course is for beginners who know basic Python. You do not need any AI or Databricks experience.

- Videos: [add playlist link]
- PDF notes: [add notes repo link]

## What we build

```text
Customer question
       |
   Supervisor
       |
       +-- Policy agent   answers from company documents (RAG)
       +-- Order agent    checks orders (tools, Genie, MCP)
       +-- Refund agent   asks a person to approve each refund
       |
Answer in a chat app
```

The project grows a little every day. This is the final design, and the parts are added as the course moves forward.

## What you need

- Basic Python: functions, loops, lists and dictionaries
- A [Databricks Free Edition](https://www.databricks.com/learn/free-edition) account

## How to start

1. Sign in to your Databricks workspace.
2. In **Workspace**, choose **Create**, then **Git folder**.
3. Paste the URL of this repo and create the folder.
4. Open the `notebooks` folder and choose the notebook for your day.
5. Run the cells from top to bottom.

You can also download one notebook and use **Import** in your workspace.

## Folder structure

```text
notebooks/
  day02_first_llm_call.ipynb
  dayNN_topic.ipynb      one notebook for each day
README.md
```

From Day 3, `notebooks/00_setup.ipynb` holds functions we have already written, such as `ask()`. Later notebooks load it, so keep it in the same folder.

## Course plan

| Module | Days | What you learn | What you build |
|---|---|---|---|
| 1. AI basics | 1 to 7 | LLMs, tokens, prompting, AI in SQL | A ticket sorter |
| 2. RAG | 8 to 17 | Documents, embeddings, search | A policy bot |
| 3. Agents | 18 to 26 | Tools, Genie, LangGraph, memory | An order agent |
| 4. MCP and multi-agent | 27 to 34 | MCP servers, supervisor | A team of three agents |
| 5. Make it safe | 35 to 38 | Tracing, evaluation, guardrails | An agent you can check |
| 6. Launch and showcase | 39 to 45 | Apps, dashboard, jobs | A live chat app for your resume |

New notebooks are added as each day is published.

## Common problems

| Problem | What to do |
|---|---|
| Model not found | Open **Playground**, see which models you have, and change the `MODEL` line |
| `No module named databricks_openai` | Run the install cell again, then the cells below it |
| `name 'ask' is not defined` | On Day 2, run Step 4 first. On later days, run the setup cell first |
| Rate limit or quota message | Free Edition has a daily limit. Wait a little, or try the next day |

## Good to know

- All Quickkart customers, orders and policies are sample data.
- AI answers change from run to run, so your output may not match the video word for word.
- Never put passwords, keys or real customer data in a notebook.

## Author

Rajbeer Singh
