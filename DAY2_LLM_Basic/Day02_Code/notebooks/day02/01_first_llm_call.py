# Databricks notebook source
# MAGIC %md
# MAGIC # Day 2 | First model call
# MAGIC Send one message to a model and read everything that comes back.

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
# MAGIC ### Which models does this workspace have?

# COMMAND ----------

from agent.config import DEFAULT_MODEL, MODELS
from agent.llm import available_models

models = available_models()
print("Available:", models)

if DEFAULT_MODEL not in models:
    print(f"Change DEFAULT_MODEL in src/agent/config.py. {DEFAULT_MODEL} does not work here.")

# COMMAND ----------

# MAGIC %md
# MAGIC ### The raw call

# COMMAND ----------

from databricks_openai import DatabricksOpenAI

client = DatabricksOpenAI()

response = client.chat.completions.create(
    model=MODELS[DEFAULT_MODEL]["endpoint"],
    messages=[
        {"role": "system", "content": "You are a helpful assistant for Quickkart."},
        {"role": "user", "content": "In one sentence, what is quick commerce?"},
    ],
    temperature=0.0,
    max_tokens=100,
)

print(response.choices[0].message.content)
print("finish_reason:", response.choices[0].finish_reason)
print("input tokens :", response.usage.prompt_tokens)
print("output tokens:", response.usage.completion_tokens)

# COMMAND ----------

# MAGIC %md
# MAGIC ### The same call with our wrapper

# COMMAND ----------

from agent.llm import ask

result = ask("In one sentence, what is quick commerce?")
print(result)

# COMMAND ----------

# MAGIC %md
# MAGIC ### The model does not know our business
# MAGIC The question has no policy in it, so the model guesses or refuses.

# COMMAND ----------

print(ask("How many hours do I have to report spoiled milk to Quickkart?").text)
