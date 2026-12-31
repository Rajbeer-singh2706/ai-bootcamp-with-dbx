"""Names shared by every notebook and module."""

CATALOG = "quickkart"
RAW_SCHEMA = "raw"
CORE_SCHEMA = "core"
VOLUME = "landing"
VOLUME_PATH = f"/Volumes/{CATALOG}/{RAW_SCHEMA}/{VOLUME}"

# ---------- Day 2: models, prices and defaults ----------

# Rates are DBUs per 1 million tokens (pay-per-token list rates, December 2026).
# Recheck them on the Databricks pricing page before quoting them.
MODELS = {
    "llama-8b": {
        "endpoint": "databricks-meta-llama-3-1-8b-instruct",
        "input_dbu": 2.143,
        "output_dbu": 6.429,
        "reasoning": False,
    },
    "gpt-oss-20b": {
        "endpoint": "databricks-gpt-oss-20b",
        "input_dbu": 1.000,
        "output_dbu": 4.286,
        "reasoning": True,
    },
    "gpt-oss-120b": {
        "endpoint": "databricks-gpt-oss-120b",
        "input_dbu": 2.143,
        "output_dbu": 8.571,
        "reasoning": True,
    },
}

DEFAULT_MODEL = "gpt-oss-20b"

# List price of one DBU in US dollars. It changes by cloud, region and contract.
DBU_PRICE_USD = 0.07

# Context window of all three models, in tokens (input + output together).
CONTEXT_WINDOW = 128_000
