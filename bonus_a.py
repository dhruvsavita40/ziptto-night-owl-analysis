from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "DATA"
OUT_DIR = ROOT / "bonus_output"
OUT_DIR.mkdir(exist_ok=True)

# Update these only if your dataset uses unusual column names.
COLUMN_HINTS = {
    "timestamp": ["created_at", "order_date", "order_datetime", "ordered_at", "timestamp", "date", "created"],
    "order_id": ["order_id", "orderid", "id"],
    "customer_id": ["customer_id", "user_id", "customerid", "userid"],
    "amount": ["order_value", "total_amount", "amount", "gmv", "aov", "order_amount", "net_gmv"],
    "category": ["category", "product_category", "item_category", "category_name"],
}

def load_files():
    tables = {}
    for p in DATA_DIR.rglob("*"):
        if p.is_file() and p.suffix.lower() in {".csv", ".xlsx", ".xls"}:
            try:
                df = pd.read_csv(p) if p.suffix.lower() == ".csv" else pd.read_excel(p)
                if not df.empty:
                    tables[p.name] = df
            except Exception as e:
                print(f"Skipping {p.name}: {e}")
    return tables

def find_col(df, key):
    normalized = {str(c).strip().lower().replace(" ", "_"): c for c in df.columns}
    for hint in COLUMN_HINTS[key]:
        if hint in normalized:
            return normalized[hint]
    for norm, original in normalized.items():
        if any(hint in norm for hint in COLUMN_HINTS[key]):
            return original
    return None

def main():
    if not DATA_DIR.exists():
        raise SystemExit("DATA folder not found. Keep this script beside your DATA folder.")
    tables = load_files()
    if not tables:
        raise SystemExit("No CSV/Excel files found in DATA. Add your source datasets first.")

    # Choose the table with the most useful required columns.
    ranked = []
    for name, df in tables.items():
        cols = {k: find_col(df, k) for k in COLUMN_HINTS}
        score = sum(cols[k] is not None for k in ["timestamp", "customer_id"])
        ranked.append((score, name, df, cols))
    ranked.sort(key=lambda x: x[0], reverse=True)
    score, name, df, cols = ranked[0]

    if not cols["timestamp"] or not cols["customer_id"]:
        print("Could not automatically identify timestamp and customer ID columns.")
        print("Files and columns found:")
        for n, d in tables.items():
            print(f"\n{n}: {list(d.columns)}")
        raise SystemExit("Edit COLUMN_HINTS at the top of bonus_a.py to match your data.")

    df = df.copy()
    df[cols["timestamp"]] = pd.to_datetime(df[cols["timestamp"]], errors="coerce")
    df = df.dropna(subset=[cols["timestamp"], cols["customer_id"]])
    if df.empty:
        raise SystemExit("No usable rows after parsing order timestamps and customer IDs.")

    # Night Owl window follows the project memo: 00:00–04:00 IST.
    hour = df[cols["timestamp"]].dt.hour
    df["daypart"] = hour.apply(lambda h: "Night Owl (00:00-04:00)" if 0 <= h < 4 else "Daytime / Other")
    summary_rows = []
    for part, g in df.groupby("daypart"):
        orders = g[cols["order_id"]].nunique() if cols["order_id"] else len(g)
        customers = g[cols["customer_id"]].nunique()
        repeat_customers = (g.groupby(cols["customer_id"]).size() > 1).sum()
        row = {
            "daypart": part,
            "orders": int(orders),
            "unique_customers": int(customers),
            "repeat_customers": int(repeat_customers),
            "repeat_rate_pct": round(100 * repeat_customers / customers, 2) if customers else 0,
        }
        if cols["amount"]:
            g[cols["amount"]] = pd.to_numeric(g[cols["amount"]], errors="coerce")
            row["total_order_value"] = round(g[cols["amount"]].sum(), 2)
            row["average_order_value"] = round(g[cols["amount"]].mean(), 2)
        summary_rows.append(row)

    summary = pd.DataFrame(summary_rows)
    summary.to_csv(OUT_DIR / "bonus_a_daypart_summary.csv", index=False)

    if cols["category"]:
        mix = (df.groupby(["daypart", cols["category"]]).size()
                 .rename("order_lines_or_rows").reset_index())
        mix["share_pct_within_daypart"] = (
            mix["order_lines_or_rows"] /
            mix.groupby("daypart")["order_lines_or_rows"].transform("sum") * 100
        ).round(2)
        mix.to_csv(OUT_DIR / "bonus_a_category_mix.csv", index=False)

    print(f"Source file: {name}")
    print("\nDaypart comparison:")
    print(summary.to_string(index=False))
    print(f"\nSaved results in: {OUT_DIR}")
    print("Note: This compares order rows/orders by time window. Confirm whether each row is one order before using in a final report.")

if __name__ == "__main__":
    main()
