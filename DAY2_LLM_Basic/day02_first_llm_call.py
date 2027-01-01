# Databricks notebook source
# MAGIC %md
# MAGIC # Day 2: What is AI? What is an LLM?

# COMMAND ----------



# COMMAND ----------

# MAGIC %md
# MAGIC **Quickkart AI Agents on Databricks**
# MAGIC
# MAGIC **Goal:** ask a model your first question from Python, then make it reply to Quickkart customers.
# MAGIC
# MAGIC **You need:** the Databricks Free Edition workspace from Day 1. Run the cells from top to bottom.

# COMMAND ----------



# COMMAND ----------

# MAGIC %md
# MAGIC ### Install the library
# MAGIC This adds the library that talks to Databricks models. Run it once each time you open the notebook.

# COMMAND ----------

# MAGIC %pip install -q -U databricks-openai
# MAGIC %restart_python

# COMMAND ----------

# MAGIC %md
# MAGIC ### Connect and choose a model
# MAGIC `client` is our connection to Databricks. It signs in as you, so there is no password or key in the code. `MODEL` is the name of the model we will use.

# COMMAND ----------

from databricks_openai import DatabricksOpenAI

client = DatabricksOpenAI()
MODEL = "databricks-gemma-3-12b"
print("Ready to use", MODEL)

# COMMAND ----------

# MAGIC %md
# MAGIC **You should see:** `Ready to use databricks-gemma-3-12b`
# MAGIC
# MAGIC **If a later step says the model was not found:** open **Playground** in the left menu and see which models you have. Then change `MODEL`, for example to `databricks-gpt-oss-20b`. With GPT OSS, Step 2 prints a list with extra parts. That is normal, and `ask()` in Step 4 handles it.

# COMMAND ----------



# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1: A normal program, without AI

# COMMAND ----------

# MAGIC %md
# MAGIC First we write a tiny support bot with a normal `if` rule. We test it with two messages that mean the same thing.

# COMMAND ----------

def simple_bot(message):
    if "late" in message:
        return "Sorry, your order is late."
    return "I don't understand."

print(simple_bot("My order is late"))
print(simple_bot("I have been waiting for an hour"))

# COMMAND ----------

# MAGIC %md
# MAGIC **You should see:** The first message works. The second one prints `I don't understand.`
# MAGIC
# MAGIC **What it means:** A normal program knows only the rules we typed. It looked for the word *late* and did not find it.

# COMMAND ----------



# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: Your first model call

# COMMAND ----------

# MAGIC %md
# MAGIC Now we send the second message to an LLM. A message has a `role` (who is speaking) and `content` (what they say).

# COMMAND ----------

question = "A customer says: I have been waiting for an hour. What is wrong?"

response = client.chat.completions.create(
    model=MODEL,
    messages=[{"role": "user", "content": question}],
)


from IPython.display import Markdown, display

answer = response.choices[0].message.content
display(Markdown(answer))

# COMMAND ----------

# MAGIC %md
# MAGIC **You should see:** A few sentences saying that the order or service is late. Your words will be different from ours.
# MAGIC
# MAGIC **What it means:** We never typed a rule for *waiting for an hour*. The model learned from a huge amount of text that this means a delay.

# COMMAND ----------



# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3: Look inside the reply

# COMMAND ----------

# MAGIC %md
# MAGIC The model sends back more than the answer. We print three parts of the `response`.

# COMMAND ----------

print("Model:", response.model)
print("Role:", response.choices[0].message.role)
print("Why it stopped:", response.choices[0].finish_reason)

# COMMAND ----------

# MAGIC %md
# MAGIC **You should see:** The model name, the role `assistant`, and the word `stop`.
# MAGIC
# MAGIC **What it means:** `assistant` means the model is speaking. `stop` means it finished its answer normally.

# COMMAND ----------



# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 4: Put the call in a function

# COMMAND ----------

# MAGIC %md
# MAGIC Typing the full call every time is slow, so we write `ask()`. We will use it in the whole course. `rules` tells the model how to behave.

# COMMAND ----------

def ask(question, rules="You are a helpful assistant."):
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": rules},
            {"role": "user", "content": question},
        ],
    )
    answer = response.choices[0].message.content
    if isinstance(answer, list):      # some models return a list
        answer = answer[-1]["text"]   # the last part is the answer
    return answer

print(ask("What is an LLM? Answer in one sentence."))

# COMMAND ----------

# MAGIC %md
# MAGIC **You should see:** One sentence that explains an LLM.
# MAGIC
# MAGIC **What it means:** A long call is now one short line. The `if` part lets the same function work with GPT OSS models, which return a list.

# COMMAND ----------



# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 5: One model, many jobs

# COMMAND ----------

# MAGIC %md
# MAGIC We give the same model three different jobs. Only the question changes.

# COMMAND ----------

jobs = [
    "Translate to Hindi: Your order is on the way.",
    "Is this message happy or angry? Reply in one word: The milk was spoiled!",
    "Write one polite line to say sorry for a late delivery.",
]
for job in jobs:
    print("JOB:", job)
    print("ANSWER:", ask(job), "\n")

# COMMAND ----------

# MAGIC %md
# MAGIC **You should see:** A Hindi sentence, one word such as `Angry`, and one polite line.
# MAGIC
# MAGIC **What it means:** One LLM can translate, sort and write. In normal programming, each job would need its own program.

# COMMAND ----------



# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 6: Same question, different rules

# COMMAND ----------

# MAGIC %md
# MAGIC We ask one question two times. The second time we also send `rules`.

# COMMAND ----------

question = "My order is late. What should I do?"

print("WITHOUT OUR RULES:\n", ask(question))

rules = "You are a Quickkart support agent. Reply in one short, polite sentence."
print("\nWITH OUR RULES:\n", ask(question, rules))

# COMMAND ----------

# MAGIC %md
# MAGIC **You should see:** A long general answer first, then one short answer that sounds like a support agent.
# MAGIC
# MAGIC **What it means:** The `system` message sets the behaviour. The `user` message brings the question. You will learn to write better rules on Day 4.

# COMMAND ----------



# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 7: What the model does not know

# COMMAND ----------

# MAGIC %md
# MAGIC We ask about an order. The model has never seen our orders table.

# COMMAND ----------

question = "What is the status of Quickkart order 1042? Reply in one sentence."
print(ask(question))

# COMMAND ----------

# MAGIC %md
# MAGIC **You should see:** The model says it cannot check the order, or it makes up a status. Both can happen.
# MAGIC
# MAGIC **What it means:** An LLM does not know your private data. When it makes something up, we call it a **hallucination**. Later we fix this by letting it search our documents (Module 2) and use tools (Module 3).

# COMMAND ----------



# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 8: Quickkart project: the first support replies

# COMMAND ----------

# MAGIC %md
# MAGIC Now we use everything together. Three customers write to Quickkart, and our bot replies to each one.

# COMMAND ----------

support_rules = """You are the support assistant of Quickkart, a grocery delivery app.
Reply in at most two short, polite sentences.
Never promise a refund. If you need order details, ask for the order number."""

customer_messages = [
    "I have been waiting for an hour!",
    "The milk was spoiled.",
    "How do I change my address?",
]
for message in customer_messages:
    print("CUSTOMER:", message)
    print("QUICKKART:", ask(message, support_rules), "\n")

# COMMAND ----------

# MAGIC %md
# MAGIC **You should see:** Three short, polite replies. Most of them ask for the order number.
# MAGIC
# MAGIC **What it means:** This is the first piece of the Quickkart AI Support Agent. It can talk, but it cannot check orders or policies yet. Read each reply, because a model does not always follow every rule.

# COMMAND ----------



# COMMAND ----------

# MAGIC %md
# MAGIC ## Try it yourself

# COMMAND ----------

# MAGIC %md
# MAGIC 1. Add your own customer message to `customer_messages` and run Step 8 again.
# MAGIC 2. Change `support_rules` so the bot replies in Hindi.
# MAGIC 3. In the *Connect* cell, set `MODEL = "databricks-gpt-oss-20b"`. Run that cell, then run Step 8 again and compare the replies.
# MAGIC
# MAGIC Tomorrow, on Day 3, we learn what tokens are, what one answer costs, and what temperature does.
