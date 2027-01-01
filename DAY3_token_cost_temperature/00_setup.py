# Databricks notebook source
# MAGIC %md
# MAGIC # Shared setup

# COMMAND ----------

# MAGIC %md
# MAGIC **Course:** Quickkart AI Agents on Databricks
# MAGIC
# MAGIC **Goal:** Keep the functions we already understand in one place, so we do not write them again every day.
# MAGIC
# MAGIC **How to use it:** Do not open this notebook every day. Later notebooks load it with `%run ./00_setup`.

# COMMAND ----------

# MAGIC %md
# MAGIC ### Connect to the models

# COMMAND ----------

from databricks_openai import DatabricksOpenAI
client = DatabricksOpenAI()
MODEL = "databricks-gemma-3-12b"

# COMMAND ----------

# MAGIC %md
# MAGIC ### Read the answer text

# COMMAND ----------

# MAGIC %md
# MAGIC Gemma returns plain text. GPT OSS returns a list, and the last part is the answer. This function handles both.

# COMMAND ----------

def get_text(response):
    content = response.choices[0].message.content
    if isinstance(content, list):
        content = content[-1].get("text", "")
    return content

# COMMAND ----------

# MAGIC %md
# MAGIC ### Ask a question (from Day 2)

# COMMAND ----------

def ask(question, rules="You are a helpful assistant."):
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": rules},
            {"role": "user", "content": question},
        ],
    )
    return get_text(response)

# COMMAND ----------

print("Setup is ready. Model:", MODEL)
