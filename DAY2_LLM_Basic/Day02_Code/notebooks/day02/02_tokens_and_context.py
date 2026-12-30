# Databricks notebook source
# MAGIC %md
# MAGIC # Day 2 | Tokens and context
# MAGIC See how text becomes tokens, and what happens at the output limit.

# COMMAND ----------

# MAGIC %pip install -q databricks-openai

# COMMAND ----------

dbutils.library.restartPython()

# COMMAND ----------

import os
import sys

# Make the src folder importable from this notebook.
sys.path.append(os.path.abspath("../../src"))

# COMMAND ----------

# MAGIC %md
# MAGIC ### Three short texts

# COMMAND ----------

from agent.llm import ask, count_tokens

samples = {
    "Question": "Where is my order?",
    "With an ID": "Where is order QK1042?",
    "JSON": '{"order_id": "QK1042"}',
}
for style, text in samples.items():
    print(f"{style:<10} {len(text):>3} characters  {count_tokens(text):>3} tokens")

# COMMAND ----------

# MAGIC %md
# MAGIC ### How big is our policy?

# COMMAND ----------

from agent.config import CONTEXT_WINDOW
from agent.policy_bot import load_policy

policy = load_policy()
policy_tokens = count_tokens(policy)
print("Policy tokens:", policy_tokens)
print(f"Share of the context window: {policy_tokens / CONTEXT_WINDOW:.2%}")
print("Policies of this size that would fit:", CONTEXT_WINDOW // policy_tokens)

# COMMAND ----------

# MAGIC %md
# MAGIC ### max_tokens cuts the answer

# COMMAND ----------

question = "Explain in five points how a quick-commerce order is delivered."

for limit in (30, 400):
    r = ask(question, max_tokens=limit)
    print(f"--- max_tokens={limit}  finish_reason={r.finish_reason}  output={r.output_tokens}")
    print(r.text, "\n")
