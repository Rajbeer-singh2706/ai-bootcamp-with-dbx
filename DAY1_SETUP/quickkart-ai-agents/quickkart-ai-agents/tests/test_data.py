import csv
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def read(name):
    with open(DATA / "orders" / f"{name}.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_orders_have_known_customers():
    ids = {c["customer_id"] for c in read("customers")}
    assert all(o["customer_id"] in ids for o in read("orders"))


def test_order_totals_match_items():
    totals = {}
    for i in read("order_items"):
        amount = int(i["quantity"]) * int(i["unit_price"])
        totals[i["order_id"]] = totals.get(i["order_id"], 0) + amount
    assert all(totals[o["order_id"]] == int(o["total_amount"]) for o in read("orders"))


def test_one_active_refund_policy():
    texts = [p.read_text(encoding="utf-8") for p in (DATA / "policies").glob("refund_*.md")]
    assert sum("status: active" in t for t in texts) == 1
