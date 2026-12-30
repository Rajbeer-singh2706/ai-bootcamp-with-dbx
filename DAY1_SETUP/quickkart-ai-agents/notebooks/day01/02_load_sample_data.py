# Databricks notebook source
# MAGIC %md
# MAGIC # Day 1.2: Load orders and policies
# MAGIC Copies the repo files into the volume, then writes Delta tables.

# COMMAND ----------

import os
import shutil
import sys

repo_root = os.path.abspath("../..")
sys.path.append(repo_root)
from src.agent.config import CATALOG, CORE_SCHEMA, VOLUME_PATH

# COMMAND ----------

for folder in ["orders", "policies"]:
    shutil.copytree(f"{repo_root}/data/{folder}", f"{VOLUME_PATH}/{folder}", dirs_exist_ok=True)
    print(folder, sorted(os.listdir(f"{VOLUME_PATH}/{folder}")))

# COMMAND ----------

SCHEMAS = {
    "customers": "customer_id STRING, name STRING, email STRING, city STRING",
    "orders": "order_id STRING, customer_id STRING, status STRING, placed_at TIMESTAMP, "
              "promised_at TIMESTAMP, delivered_at TIMESTAMP, total_amount INT",
    "order_items": "order_id STRING, product STRING, quantity INT, unit_price INT",
}

for table, schema in SCHEMAS.items():
    df = spark.read.csv(
        f"{VOLUME_PATH}/orders/{table}.csv", header=True, schema=schema, mode="FAILFAST",
        timestampFormat="dd-MM-yyyy HH:mm",
    )
    df.write.mode("overwrite").saveAsTable(f"{CATALOG}.{CORE_SCHEMA}.{table}")
    print(table, df.count())
