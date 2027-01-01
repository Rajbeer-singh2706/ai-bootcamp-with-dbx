# Databricks notebook source
# MAGIC %md
# MAGIC # Day 3: Tokens, Cost and Temperature

# COMMAND ----------

# MAGIC %md
# MAGIC **Course:** Quickkart AI Agents on Databricks
# MAGIC
# MAGIC **Goal:** Find out how many tokens an answer uses, what it costs, and how temperature changes it.
# MAGIC
# MAGIC **You need:** Day 2 finished, and the notebook `00_setup` in the same folder as this one.

# COMMAND ----------

# MAGIC %md
# MAGIC ### Install the package

# COMMAND ----------

# MAGIC %pip install -q databricks-openai

# COMMAND ----------

# MAGIC %md
# MAGIC ### Restart Python so it can use the package

# COMMAND ----------

dbutils.library.restartPython()

# COMMAND ----------

# MAGIC %md
# MAGIC ### Load our functions from Day 2

# COMMAND ----------

# MAGIC %run ./00_setup

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1: See the tokens in one answer

# COMMAND ----------

# MAGIC %md
# MAGIC Every reply comes with a small report called `usage`. It tells us how many tokens went in and how many came out.

# COMMAND ----------

response = client.chat.completions.create(
    model=MODEL,
    messages=[{"role": "user", "content": "In one sentence, what is quick commerce?"}],
)
print(get_text(response))
print("Input tokens :", response.usage.prompt_tokens)
print("Output tokens:", response.usage.completion_tokens)

# COMMAND ----------

# MAGIC %md
# MAGIC **You should see:** One sentence, then two numbers.
# MAGIC
# MAGIC **What it means:** Input tokens are what we sent. Output tokens are what the model wrote. We pay for both.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: Write one function for our tests

# COMMAND ----------

# MAGIC %md
# MAGIC We will call the model many times today. This function saves typing. It has two new settings: `max_tokens` and `temperature`. We test each one below.

# COMMAND ----------

def call_model(question, rules="You are a helpful assistant.", max_tokens=300, temperature=0):
    return client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": rules},
            {"role": "user", "content": question},
        ],
        max_tokens=max_tokens,
        temperature=temperature,
    )

print(get_text(call_model("Say hello in five words.")))

# COMMAND ----------

# MAGIC %md
# MAGIC **You should see:** A short hello.
# MAGIC
# MAGIC **What it means:** The function works. It returns the full response, so we can read the text and also the token numbers.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3: Count tokens for short and long messages

# COMMAND ----------

# MAGIC %md
# MAGIC We send three customer messages and compare the number of words with the number of input tokens.

# COMMAND ----------

messages = [
    "Hi",
    "Where is my order?",
    "My milk was spoiled and I want a refund for order QK1042.",
]
for message in messages:
    response = call_model(message, max_tokens=10)
    print(len(message.split()), "words ->", response.usage.prompt_tokens, "input tokens")

# COMMAND ----------

# MAGIC %md
# MAGIC **You should see:** The token number grows when the message gets longer. Even "Hi" uses several tokens.
# MAGIC
# MAGIC **What it means:** Tokens are not the same as words. The rules we send with each question are also counted, so "Hi" is never just one token.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 4: Limit the length of the answer

# COMMAND ----------

# MAGIC %md
# MAGIC `max_tokens` is the most tokens the model may write. We ask the same question with a small limit and a bigger limit.

# COMMAND ----------

question = "Explain in three short points how a grocery order is delivered."
for limit in [20, 300]:
    response = call_model(question, max_tokens=limit)
    print("Limit:", limit, "| Finish reason:", response.choices[0].finish_reason)
    print(get_text(response))
    print()

# COMMAND ----------

# MAGIC %md
# MAGIC **You should see:** With 20, the answer stops in the middle and the reason is `length`. With 300, the answer is complete and the reason is `stop`.
# MAGIC
# MAGIC **What it means:** `max_tokens` cuts the answer. It does not ask the model to write a shorter one. For a short answer, ask for it in the question.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 5: Write down the prices

# COMMAND ----------

# MAGIC %md
# MAGIC Each model has one price for input tokens and a higher price for output tokens. These are US dollars for 1 million tokens, checked in January 2027.

# COMMAND ----------

PRICES = {
    "databricks-gemma-3-12b": {"input": 0.15, "output": 0.50},
    "databricks-gpt-oss-20b": {"input": 0.07, "output": 0.30},
    "databricks-gpt-oss-120b": {"input": 0.15, "output": 0.60},
}

for model in PRICES:
    print(model, PRICES[model])

# COMMAND ----------

# MAGIC %md
# MAGIC **You should see:** Three models, each with two prices.
# MAGIC
# MAGIC **What it means:** Output costs more than input in every model. Prices change and depend on your region, so check the Databricks pricing page before you use them at work.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 6: Calculate the cost of one answer

# COMMAND ----------

# MAGIC %md
# MAGIC The sum is simple: tokens multiplied by price, divided by 1 million. We do it once for input and once for output, then add them.

# COMMAND ----------

def get_cost(model, input_tokens, output_tokens):
    price = PRICES[model]
    input_cost = input_tokens * price["input"] / 1_000_000
    output_cost = output_tokens * price["output"] / 1_000_000
    return input_cost + output_cost

response = call_model("Give three tips to keep vegetables fresh.")
cost = get_cost(MODEL, response.usage.prompt_tokens, response.usage.completion_tokens)
print("Cost of this answer: $" + format(cost, ".8f"))

# COMMAND ----------

# MAGIC %md
# MAGIC **You should see:** A very small number, starting with $0.0000 or $0.0001.
# MAGIC
# MAGIC **What it means:** One answer costs almost nothing. On Free Edition you do not get a bill, but a company pays this for every answer.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 7: Calculate the cost of one month

# COMMAND ----------

# MAGIC %md
# MAGIC Now imagine 1,000 questions every day for 30 days. Each question uses 200 input tokens and 100 output tokens. This cell does not call a model. It is only maths.

# COMMAND ----------

questions = 1000 * 30
for model in PRICES:
    monthly_cost = get_cost(model, 200, 100) * questions
    print(model, "-> $" + format(monthly_cost, ".2f"), "per month")

# COMMAND ----------

# MAGIC %md
# MAGIC **You should see:** Gemma 3 12B: $2.40, GPT OSS 20B: $1.32, GPT OSS 120B: $2.70.
# MAGIC
# MAGIC **What it means:** Small costs add up, and the model you choose changes the bill. GPT OSS models also write hidden thinking, which counts as output tokens, so their real cost can be higher than this.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 8: Change the temperature

# COMMAND ----------

# MAGIC %md
# MAGIC Temperature controls how much the answer can change. We ask for the same message three times at 0 and three times at 1.

# COMMAND ----------

question = "Write one short app notification for a mango sale."
for temperature in [0, 1]:
    print("Temperature:", temperature)
    for i in range(3):
        response = call_model(question, temperature=temperature)
        print("-", get_text(response))
    print()

# COMMAND ----------

# MAGIC %md
# MAGIC **You should see:** At 0, the three messages are the same or almost the same. At 1, they are usually different.
# MAGIC
# MAGIC **What it means:** Use 0 when you want steady answers, such as refund questions. Use a higher number when you want new ideas. Temperature 0 does not make an answer correct.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 9: Add a cost meter to Quickkart

# COMMAND ----------

# MAGIC %md
# MAGIC Our support assistant now reports the cost of every answer. We use temperature 0 because customers should get steady answers.

# COMMAND ----------

RULES = "You are the support assistant of Quickkart, a grocery delivery app. Answer in two short sentences."
def ask_with_cost(question):
    response = call_model(question, rules=RULES)
    cost = get_cost(MODEL, response.usage.prompt_tokens, response.usage.completion_tokens)
    return get_text(response), cost

total = 0
for question in ["Where is my order?", "My milk was spoiled. What can I do?", "How do I cancel an order?"]:
    answer, cost = ask_with_cost(question)
    total = total + cost
    print("Customer:", question, "\nQuickkart:", answer, "\nCost: $" + format(cost, ".8f"), "\n")
print("Total: $" + format(total, ".8f"))

# COMMAND ----------

# MAGIC %md
# MAGIC **You should see:** Three answers, the cost of each one, and the total.
# MAGIC
# MAGIC **What it means:** Quickkart can now say what each answer costs. The answers may still be guesses, because the model has not read our policies. We fix that in Module 2.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Try it yourself

# COMMAND ----------

# MAGIC %md
# MAGIC 1. In Step 3, add "Where is my order?" written in Hindi or your own language. Is the token number different from English?
# MAGIC 2. In Step 7, change 1,000 questions a day to 10,000. Which model is the cheapest, and by how much?
# MAGIC 3. In Step 8, ask "Is a mango a fruit? Answer yes or no." Does temperature still change the answer?
# MAGIC
# MAGIC **Tomorrow:** Day 4 is prompting. We ask the same question in a better way and get a much better answer.
