# Databricks notebook source
# MAGIC %md
# MAGIC # Day 1.1: Unity Catalog setup
# MAGIC Creates the catalog, the `raw` and `core` schemas and the landing volume. Safe to run again.

# COMMAND ----------

import os
import sys

sys.path.append(os.path.abspath("../.."))
from src.agent.config import CATALOG, CORE_SCHEMA, RAW_SCHEMA, VOLUME, VOLUME_PATH

# COMMAND ----------

try:
    spark.sql(f"CREATE CATALOG IF NOT EXISTS {CATALOG}")
except Exception as error:
    raise RuntimeError(
        f"Could not create catalog '{CATALOG}' with SQL. Create it in Catalog Explorer, "
        "then run this notebook again."
    ) from error

# COMMAND ----------

spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOG}.{RAW_SCHEMA} COMMENT 'Files as received'")
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOG}.{CORE_SCHEMA} COMMENT 'Tables used by the agent'")
spark.sql(f"CREATE VOLUME IF NOT EXISTS {CATALOG}.{RAW_SCHEMA}.{VOLUME}")
print("Volume ready:", VOLUME_PATH)
