# Databricks notebook source
# MAGIC %md
# MAGIC # Day 2 | Temperature
# MAGIC Ask the same thing five times at two temperatures and count the different answers.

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

from agent.llm import ask


def repeat(prompt, temperature, times=5):
    answers = [ask(prompt, temperature=temperature, max_tokens=200).text for _ in range(times)]
    print(f"temperature={temperature}: {len(set(answers))} different answers out of {times}")
    for a in answers:
        print("  -", a)

# COMMAND ----------

prompt = "Write one short push notification for a Quickkart mango sale."

repeat(prompt, temperature=0.0)
repeat(prompt, temperature=1.0)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Try it on a factual question

# COMMAND ----------

prompt = "Reply with one word. Is a mango a fruit or a vegetable?"

repeat(prompt, temperature=0.0)
repeat(prompt, temperature=1.0)
