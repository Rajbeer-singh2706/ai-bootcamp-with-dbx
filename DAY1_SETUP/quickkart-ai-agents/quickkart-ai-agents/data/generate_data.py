"""Create the Quickkart sample orders. Fixed seed, so every run gives the same rows."""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)
OUT = Path(__file__).parent / "orders"
OUT.mkdir(exist_ok=True)

PRODUCTS = [("Milk 1L", 68), ("Bread", 45), ("Eggs 12", 96), ("Banana 6", 48),
            ("Rice 5kg", 420), ("Curd 400g", 40), ("Chips", 30), ("Ice Cream", 180)]
NAMES = ["Aarav", "Diya", "Kabir", "Meera", "Rohan", "Sana", "Vikram", "Isha", "Arjun", "Neha"]
CITIES = ["Bangalore", "Delhi", "Mumbai", "Pune", "Hyderabad"]
STATUSES = ["DELIVERED"] * 6 + ["OUT_FOR_DELIVERY", "PACKING", "CANCELLED", "DELAYED"]


def write(name, header, rows):
    with open(OUT / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


customers = [(f"C{i:03d}", name, f"{name.lower()}@example.com", random.choice(CITIES))
             for i, name in enumerate(NAMES, start=1)]

orders, items = [], []
start = datetime(2026, 12, 1, 8, 0)
for n in range(1, 101):
    order_id = f"QK{1000 + n}"
    customer_id = random.choice(customers)[0]
    placed = start + timedelta(hours=random.randint(0, 600), minutes=random.randint(0, 59))
    status = random.choice(STATUSES)
    promised = placed + timedelta(minutes=15)
    delivered = ""
    if status == "DELIVERED":
        delivered = placed + timedelta(minutes=random.randint(8, 40))
    total = 0
    for product, price in random.sample(PRODUCTS, random.randint(1, 4)):
        qty = random.randint(1, 3)
        items.append((order_id, product, qty, price))
        total += qty * price
    orders.append((order_id, customer_id, status, placed, promised, delivered, total))

write("customers", ["customer_id", "name", "email", "city"], customers)
write("orders", ["order_id", "customer_id", "status", "placed_at",
                 "promised_at", "delivered_at", "total_amount"], orders)
write("order_items", ["order_id", "product", "quantity", "unit_price"], items)
print(len(customers), len(orders), len(items))
