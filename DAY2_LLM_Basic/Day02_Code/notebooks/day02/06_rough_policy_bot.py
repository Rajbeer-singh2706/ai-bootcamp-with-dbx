# Databricks notebook source
# MAGIC %md
# MAGIC # Day 2 | Rough policy bot
# MAGIC Paste one policy into the prompt and answer customer questions from it.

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

from agent.config import DEFAULT_MODEL
from agent.llm import cost_usd, count_tokens
from agent.policy_bot import answer, build_messages, load_policy

policy = load_policy()
MODEL = DEFAULT_MODEL  # change this to the model you chose in notebook 05

# COMMAND ----------

# MAGIC %md
# MAGIC ### What the model actually receives

# COMMAND ----------

for m in build_messages("My milk was spoiled. How long do I have to report it?", policy):
    print(f"[{m['role'].upper()}]\n{m['content']}\n")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Questions the policy can answer

# COMMAND ----------

def show(question):
    r = answer(question, policy=policy, model=MODEL)
    print(f"Customer: {question}\nBot     : {r.text}")
    print(f"          {r.input_tokens} in, {r.output_tokens} out, {r.latency_s}s\n")


show("My milk was spoiled. How long do I have to report it?")
show("My order came 45 minutes late. What do I get back?")
show("How many days does a UPI refund take?")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Questions the policy cannot answer
# MAGIC The right reply is "I don't know".

# COMMAND ----------

show("What is the monthly price of Quickkart Plus membership?")
show("Where is my order QK1042 right now?")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Why this does not scale
# MAGIC Every question carries the full policy text. See the cost when the policies grow.

# COMMAND ----------

# The rules are sent once. Only the policy text grows.
policy_tokens = count_tokens(policy, model=MODEL)
rules_tokens = answer("Hi", policy=policy, model=MODEL).input_tokens - policy_tokens
per_month = 10_000 * 30

for n in (1, 10, 50, 400):
    tokens = rules_tokens + policy_tokens * n
    monthly = cost_usd(MODEL, tokens, 40) * per_month
    fits = "fits" if tokens < 128_000 else "does NOT fit"
    print(f"{n:>3} x policy  {tokens:>7,} input tokens  {fits:<12}  ${monthly:>10,.2f} per month")
