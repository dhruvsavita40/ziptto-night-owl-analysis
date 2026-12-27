from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "DATA"
OUT_DIR = ROOT / "bonus_output"
OUT_DIR.mkdir(exist_ok=True)

TIMESTAMP_HINTS = ["created_at", "order_date", "order_datetime", "ordered_at", "timestamp", "date", "created"]

def load_tables():
    result = {}
    for p in DATA_DIR.rglob("*"):
        if p.is_file() and p.suffix.lower() in {".csv", ".xlsx", ".xls"}:
            try:
                d = pd.read_csv(p) if p.suffix.lower() == ".csv" else pd.read_excel(p)
                if not d.empty:
                    result[p.name] = d
            except Exception as e:
                print(f"Skipping {p.name}: {e}")
    return result

def find_timestamp(df):
    normalized = {str(c).strip().lower().replace(" ", "_"): c for c in df.columns}
    for hint in TIMESTAMP_HINTS:
        if hint in normalized:
            return normalized[hint]
    for n, original in normalized.items():
        if any(h in n for h in TIMESTAMP_HINTS):
            return original
    return None

def mape(actual, predicted):
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    mask = actual != 0
    return float(np.mean(np.abs((actual[mask] - predicted[mask]) / actual[mask])) * 100) if mask.any() else float("nan")

def main():
    if not DATA_DIR.exists():
        raise SystemExit("DATA folder not found. Keep this script beside your DATA folder.")
    tables = load_tables()
    ranked = []
    for name, df in tables.items():
        col = find_timestamp(df)
        if col is not None:
            ranked.append((len(df), name, df, col))
    if not ranked:
        print("Could not identify a timestamp column. Files and columns:")
        for n, d in tables.items():
            print(f"\n{n}: {list(d.columns)}")
        raise SystemExit("Edit TIMESTAMP_HINTS in bonus_b.py to match your order timestamp column.")
    _, name, df, ts_col = max(ranked, key=lambda x: x[0])

    dates = pd.to_datetime(df[ts_col], errors="coerce").dropna().dt.floor("D")
    daily = dates.value_counts().sort_index().asfreq("D", fill_value=0).astype(float)
    if len(daily) < 21:
        raise SystemExit(f"Only {len(daily)} calendar days found. Need at least 21 days for a basic holdout evaluation.")

    # Hold out the latest 7 days; forecast them using a weekly seasonal-naive baseline.
    train, test = daily.iloc[:-7], daily.iloc[-7:]
    if len(train) >= 7:
        seasonal_pred = np.array([train.iloc[-7 + (i % 7)] for i in range(7)], dtype=float)
    else:
        seasonal_pred = np.repeat(train.mean(), 7)
    eval_df = pd.DataFrame({"date": test.index, "actual_orders": test.values, "predicted_orders": seasonal_pred})
    eval_df["absolute_error"] = (eval_df["actual_orders"] - eval_df["predicted_orders"]).abs()
    eval_df.to_csv(OUT_DIR / "bonus_b_holdout_evaluation.csv", index=False)
    rmse = float(np.sqrt(np.mean((test.values - seasonal_pred) ** 2)))
    score_mape = mape(test.values, seasonal_pred)

    # Fit a simple seasonal-naive weekly baseline on all history for the next 28 days.
    future_dates = pd.date_range(daily.index.max() + pd.Timedelta(days=1), periods=28, freq="D")
    forecast_values = np.array([daily.iloc[-7 + (i % 7)] for i in range(28)], dtype=float)
    forecast = pd.DataFrame({"date": future_dates, "forecast_orders": np.maximum(0, forecast_values).round(0).astype(int)})
    forecast.to_csv(OUT_DIR / "bonus_b_28_day_forecast.csv", index=False)
    daily.rename("orders").to_csv(OUT_DIR / "bonus_b_daily_order_counts.csv")

    print(f"Source file: {name}")
    print(f"Timestamp column: {ts_col}")
    print(f"History: {daily.index.min().date()} to {daily.index.max().date()} ({len(daily)} days)")
    print(f"7-day holdout RMSE: {rmse:.2f}")
    print(f"7-day holdout MAPE: {score_mape:.2f}% (undefined for all-zero actual days)")
    print("\nNext 28 days forecast:")
    print(forecast.to_string(index=False))
    print(f"\nSaved results in: {OUT_DIR}")
    print("Method: weekly seasonal-naive baseline (same weekday's recent order count). This is a transparent baseline, not a Prophet/SARIMAX model.")

if __name__ == "__main__":
    main()
