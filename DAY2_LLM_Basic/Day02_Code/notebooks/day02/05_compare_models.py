# Databricks notebook source
# MAGIC %md
# MAGIC # Day 2 | Compare models
# MAGIC Run eight questions on each model, build a scorecard and choose a model.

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

import json

import pandas as pd

from agent.compare import pick_model, run_comparison, summarize
from agent.llm import available_models
from agent.policy_bot import load_policy

# COMMAND ----------

with open("../../data/day02/test_questions.json", encoding="utf-8") as f:
    questions = json.load(f)

models = available_models()
print(f"{len(models)} models x {len(questions)} questions = {len(models) * len(questions)} calls")

rows = run_comparison(models, questions, load_policy())
display(pd.DataFrame(rows))

# COMMAND ----------

# MAGIC %md
# MAGIC ### Scorecard

# COMMAND ----------

summary = summarize(rows)
display(pd.DataFrame(summary))

# COMMAND ----------

# MAGIC %md
# MAGIC ### Choose with a rule, not a feeling
# MAGIC Change the two limits and see whether the choice changes.

# COMMAND ----------

choice = pick_model(summary, min_correct=7, max_latency_s=5.0)
print("Chosen model:", choice or "none passed, so read the wrong answers first")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Read the wrong answers
# MAGIC The check looks for expected words, so it can mark a good answer as wrong.

# COMMAND ----------

for r in rows:
    if not r["correct"]:
        print(f"{r['model']} | {r['id']} | {r['question']}\n  -> {r['answer'] or r['error']}\n")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Optional: save the results
# MAGIC Fill the widget with a full table name, such as `catalog.schema.day02_model_comparison`.

# COMMAND ----------

dbutils.widgets.text("results_table", "")
results_table = dbutils.widgets.get("results_table").strip()

if results_table:
    spark.createDataFrame(pd.DataFrame(rows)).write.mode("overwrite").saveAsTable(results_table)
    print("Saved to", results_table)
else:
    print("Not saved: results_table is empty")
