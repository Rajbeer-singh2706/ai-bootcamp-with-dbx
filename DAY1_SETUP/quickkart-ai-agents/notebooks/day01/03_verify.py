# Databricks notebook source
# MAGIC %md
# MAGIC # Day 1.3: Verify the setup
# MAGIC Every check must pass before Day 2.

# COMMAND ----------

import os
import sys

sys.path.append(os.path.abspath("../.."))
from src.agent.config import CATALOG, CORE_SCHEMA, VOLUME_PATH

db = f"{CATALOG}.{CORE_SCHEMA}"

# COMMAND ----------

def scalar(query):
    return spark.sql(query).first()[0]


checks = {
    "10 customers": scalar(f"SELECT COUNT(*) FROM {db}.customers") == 10,
    "100 orders": scalar(f"SELECT COUNT(*) FROM {db}.orders") == 100,
    "order totals match items": scalar(f"""
        SELECT COUNT(*) FROM {db}.orders o
        LEFT JOIN (SELECT order_id, SUM(quantity * unit_price) AS amount
                   FROM {db}.order_items GROUP BY order_id) i USING (order_id)
        WHERE i.amount IS NULL OR i.amount <> o.total_amount""") == 0,
    "5 policy files": len(os.listdir(f"{VOLUME_PATH}/policies")) == 5,
}

for name, passed in checks.items():
    print("PASS" if passed else "FAIL", name)
assert all(checks.values()), "Setup incomplete"

# COMMAND ----------

display(spark.sql(f"SELECT status, COUNT(*) AS orders FROM {db}.orders GROUP BY status ORDER BY orders DESC"))
