"""Generate synthetic Shopify-style store data as CSV files in data/raw/.

The data is deliberately a little messy, like a real API export:
money as strings, timestamps with a timezone offset, mixed-case emails,
guest checkouts with no customer, and a few duplicated order rows.
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
N_CUSTOMERS = 2_000
N_ORDERS = 8_000
START = pd.Timestamp("2024-01-01", tz="America/Toronto")
END = pd.Timestamp("2026-10-31", tz="America/Toronto")
OUT = Path("data/raw")

# (title, product_type, price)
PRODUCTS = [
    ("Original Hybrid Mattress - Queen", "Mattress", 999.00),
    ("Original Hybrid Mattress - King", "Mattress", 1199.00),
    ("Luxury Hybrid Mattress - Queen", "Mattress", 1499.00),
    ("Luxury Hybrid Mattress - King", "Mattress", 1749.00),
    ("Memory Foam Mattress - Queen", "Mattress", 749.00),
    ("Down Alternative Pillow", "Pillow", 69.00),
    ("Shredded Foam Pillow", "Pillow", 89.00),
    ("Percale Sheet Set - Queen", "Bedding", 179.00),
    ("Sateen Sheet Set - Queen", "Bedding", 199.00),
    ("All Season Duvet - Queen", "Bedding", 249.00),
    ("Waterproof Mattress Protector - Queen", "Bedding", 99.00),
    ("Wooden Bed Frame - Queen", "Bed Frame", 899.00),
    ("Upholstered Bed Frame - Queen", "Bed Frame", 1099.00),
]
FIRST = ["Alex", "Sam", "Jordan", "Taylor", "Morgan", "Casey", "Riley", "Jamie", "Avery", "Quinn"]
LAST = ["Smith", "Lee", "Brown", "Wilson", "Martin", "Tremblay", "Roy", "Singh", "Chen", "Nguyen"]
PROVINCES = ["ON", "BC", "QC", "AB", "MB", "NS", "SK"]
PROVINCE_WEIGHTS = [0.40, 0.18, 0.17, 0.12, 0.05, 0.05, 0.03]


def iso(ts: pd.Series) -> pd.Series:
    """Format timestamps like Shopify's API: 2025-03-01T14:05:09-05:00."""
    s = ts.dt.strftime("%Y-%m-%dT%H:%M:%S%z")
    return s.str[:-2] + ":" + s.str[-2:]


def money(x: pd.Series) -> pd.Series:
    """Format numbers as strings with two decimals, like Shopify's API."""
    return x.round(2).map(lambda v: f"{v:.2f}")


def make_products() -> pd.DataFrame:
    df = pd.DataFrame(PRODUCTS, columns=["title", "product_type", "price"])
    df.insert(0, "id", range(7_000_001, 7_000_001 + len(df)))
    df["vendor"] = "Example Sleep Co"
    df["price"] = money(df["price"])
    return df


def random_times(rng, n: int) -> pd.Series:
    """Order times with a November (Black Friday) bump and steady growth."""
    days = (END - START).days
    # Weight each day: growth over time, plus extra weight in late November.
    day_index = np.arange(days)
    dates = START + pd.to_timedelta(day_index, unit="D")
    weight = 1 + day_index / days
    weight[(dates.month == 11) & (dates.day >= 20)] *= 3
    picked = rng.choice(day_index, size=n, p=weight / weight.sum())
    seconds = rng.integers(8 * 3600, 23 * 3600, size=n)
    return pd.Series(START + pd.to_timedelta(picked, unit="D") + pd.to_timedelta(seconds, unit="s"))


def main() -> None:
    rng = np.random.default_rng(SEED)
    OUT.mkdir(parents=True, exist_ok=True)

    products = make_products()

    # Orders: a few customers order many times, most order once.
    order_times = random_times(rng, N_ORDERS).sort_values().reset_index(drop=True)
    customer_ids = np.arange(1, N_CUSTOMERS + 1) + 5_000_000
    popularity = rng.pareto(1.5, N_CUSTOMERS) + 1
    order_customer = rng.choice(customer_ids, size=N_ORDERS, p=popularity / popularity.sum())
    guest = rng.random(N_ORDERS) < 0.05
    orders = pd.DataFrame({
        "id": np.arange(1, N_ORDERS + 1) + 4_000_000_000,
        "order_number": np.arange(1001, 1001 + N_ORDERS),
        "customer_id": pd.array(np.where(guest, pd.NA, order_customer), dtype="Int64"),
        "created_at_ts": order_times,
        "currency": "CAD",
    })

    # Order lines: 1 to 3 items, mattresses less likely than small items.
    is_mattress = (products["product_type"] == "Mattress").to_numpy()
    product_p = np.where(is_mattress, 0.5, 1.0)
    product_p = product_p / product_p.sum()
    line_rows = []
    line_id = 9_000_000_000
    for order_id in orders["id"]:
        for _ in range(rng.choice([1, 2, 3], p=[0.55, 0.30, 0.15])):
            p = products.iloc[rng.choice(len(products), p=product_p)]
            qty = 1 if p["product_type"] in ("Mattress", "Bed Frame") else int(rng.choice([1, 2], p=[0.7, 0.3]))
            line_id += 1
            line_rows.append((line_id, order_id, p["id"], p["title"], qty, float(p["price"])))
    lines = pd.DataFrame(line_rows, columns=["id", "order_id", "product_id", "title", "quantity", "price_num"])
    lines["discount_num"] = np.where(rng.random(len(lines)) < 0.15, (lines["price_num"] * lines["quantity"] * 0.10).round(2), 0.0)

    # Order totals from the lines. Tax is a flat 13% as a simplification.
    sums = lines.assign(gross=lines["price_num"] * lines["quantity"]).groupby("order_id")[["gross", "discount_num"]].sum()
    orders = orders.merge(sums, left_on="id", right_index=True)
    orders["subtotal_num"] = orders["gross"] - orders["discount_num"]
    orders["tax_num"] = (orders["subtotal_num"] * 0.13).round(2)
    orders["total_num"] = orders["subtotal_num"] + orders["tax_num"]

    # Refunds: mattresses come with a 100-night trial, so some come back.
    refund_rows = []
    refund_id = 3_000_000_000
    mattress_orders = set(lines.loc[lines["title"].str.contains("Mattress -"), "order_id"])
    for o in orders.itertuples():
        chance = 0.10 if o.id in mattress_orders else 0.03
        if rng.random() < chance:
            refund_id += 1
            full = rng.random() < 0.7
            amount = o.total_num if full else round(o.total_num * rng.uniform(0.1, 0.5), 2)
            when = o.created_at_ts + pd.Timedelta(days=int(rng.integers(3, 100)))
            reason = rng.choice(["trial_return", "damaged", "changed_mind", "other"], p=[0.5, 0.15, 0.25, 0.10])
            refund_rows.append((refund_id, o.id, when, amount, reason, full))
    refunds = pd.DataFrame(refund_rows, columns=["id", "order_id", "created_at_ts", "amount_num", "reason", "full"])
    refunds = refunds[refunds["created_at_ts"] <= END]

    status = pd.Series("paid", index=orders["id"])
    status[refunds.loc[refunds["full"], "order_id"]] = "refunded"
    status[refunds.loc[~refunds["full"], "order_id"]] = "partially_refunded"
    orders["financial_status"] = orders["id"].map(status)

    # Customers: signed up shortly before their first order.
    first_order = orders.dropna(subset=["customer_id"]).groupby("customer_id")["created_at_ts"].min()
    customers = pd.DataFrame({"id": customer_ids})
    customers["created_at_ts"] = customers["id"].map(first_order)
    never_ordered = customers["created_at_ts"].isna()
    customers.loc[never_ordered, "created_at_ts"] = random_times(rng, never_ordered.sum()).to_numpy()
    customers["created_at_ts"] = customers["created_at_ts"] - pd.to_timedelta(rng.integers(0, 3600, len(customers)), unit="s")
    customers["first_name"] = rng.choice(FIRST, len(customers))
    customers["last_name"] = rng.choice(LAST, len(customers))
    emails = (customers["first_name"] + "." + customers["last_name"] + customers["id"].astype(str).str[-4:] + "@example.com").str.lower()
    messy = rng.random(len(customers)) < 0.10
    emails[messy] = "  " + emails[messy].str.upper() + " "
    customers["email"] = emails
    customers["province"] = rng.choice(PROVINCES, len(customers), p=PROVINCE_WEIGHTS)
    customers["accepts_marketing"] = rng.random(len(customers)) < 0.6

    # Format like the API, then write.
    customers["created_at"] = iso(customers["created_at_ts"])
    customers = customers[["id", "email", "first_name", "last_name", "province", "accepts_marketing", "created_at"]]

    orders["created_at"] = iso(orders["created_at_ts"])
    orders["subtotal_price"] = money(orders["subtotal_num"])
    orders["total_discounts"] = money(orders["discount_num"])
    orders["total_tax"] = money(orders["tax_num"])
    orders["total_price"] = money(orders["total_num"])
    orders = orders[["id", "order_number", "customer_id", "created_at", "currency", "financial_status",
                     "subtotal_price", "total_discounts", "total_tax", "total_price"]]
    # Messiness: about 1% of orders appear twice, like a re-pulled API page.
    orders = pd.concat([orders, orders.sample(frac=0.01, random_state=SEED)]).sort_values("id")

    lines["price"] = money(lines["price_num"])
    lines["total_discount"] = money(lines["discount_num"])
    lines = lines[["id", "order_id", "product_id", "title", "quantity", "price", "total_discount"]]

    refunds["created_at"] = iso(refunds["created_at_ts"])
    refunds["amount"] = money(refunds["amount_num"])
    refunds = refunds[["id", "order_id", "created_at", "amount", "reason"]]

    for name, df in [("customers", customers), ("products", products), ("orders", orders),
                     ("order_lines", lines), ("refunds", refunds)]:
        df.to_csv(OUT / f"{name}.csv", index=False)
        print(f"{name:12s} {len(df):>6,} rows")


if __name__ == "__main__":
    main()
