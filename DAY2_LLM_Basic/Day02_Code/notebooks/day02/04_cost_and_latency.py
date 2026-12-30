# Databricks notebook source
# MAGIC %md
# MAGIC # Day 2 | Cost and latency
# MAGIC Calculate what a call costs, and see why streaming feels faster.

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
# MAGIC ### Cost of one call

# COMMAND ----------

from agent.config import MODELS
from agent.llm import ask, ask_stream, cost_usd

r = ask("Give three tips to keep vegetables fresh.")
print("Input tokens :", r.input_tokens)
print("Output tokens:", r.output_tokens)
print(f"Cost         : ${r.cost_usd:.8f}")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Cost of a month
# MAGIC 10,000 questions a day, 450 input tokens and 40 output tokens each.

# COMMAND ----------

questions_per_month = 10_000 * 30

for model in MODELS:
    monthly = cost_usd(model, 450, 40) * questions_per_month
    print(f"{model:<14} ${monthly:,.2f} per month")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Normal call and streaming call

# COMMAND ----------

prompt = "Explain in 150 words how dark stores work."

normal = ask(prompt)
print(f"Normal: nothing on screen for {normal.latency_s}s\n")

streamed = ask_stream(prompt)
print(f"\nStreaming: first text after {streamed['first_text_s']}s, finished after {streamed['total_s']}s")
