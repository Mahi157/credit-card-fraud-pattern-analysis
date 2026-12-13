import os
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

def generate_synthetic_transactions(n_rows=10000, seed=42):
    rng = np.random.default_rng(seed)
    os.makedirs("data", exist_ok=True)

    customer_ids = [f"CUST_{i:04d}" for i in range(1, 501)]
    merchant_ids = [f"MERCH_{i:03d}" for i in range(1, 101)]
    categories = ["Grocery", "Electronics", "Travel", "Dining", "Online_Retail", "Gaming"]

    base_time = datetime(2026, 10, 1, 0, 0, 0)
    timestamps = [base_time + timedelta(minutes=int(x)) for x in rng.integers(0, 43200, size=n_rows)]
    customers = rng.choice(customer_ids, size=n_rows)
    merchants = rng.choice(merchant_ids, size=n_rows)
    cats = rng.choice(categories, size=n_rows)
    amounts = np.round(rng.lognormal(mean=3.8, sigma=0.8, size=n_rows), 2)
    is_online = rng.choice([0, 1], size=n_rows, p=[0.6, 0.4])
    is_fraud = np.zeros(n_rows, dtype=int)

    df = pd.DataFrame({
        "transaction_id": [f"TX_{i:06d}" for i in range(1, n_rows + 1)],
        "customer_id": customers,
        "merchant_id": merchants,
        "merchant_category": cats,
        "tx_timestamp": timestamps,
        "amount": amounts,
        "is_online": is_online,
        "is_fraud_label": is_fraud,
    })

    # Inject realistic fraud patterns (approx 2% fraud)
    # Pattern A: Velocity burst across midnight boundary
    burst_rows = []
    for idx in range(30):
        cust = f"CUST_{idx+1:04d}"
        t0 = datetime(2026, 10, 15, 23, 56, 0) + timedelta(days=idx % 10)
        for j in range(4):
            burst_rows.append({
                "transaction_id": f"TX_FRAUD_V_{idx}_{j}",
                "customer_id": cust,
                "merchant_id": "MERCH_099",
                "merchant_category": "Online_Retail",
                "tx_timestamp": t0 + timedelta(minutes=j * 2),
                "amount": round(float(rng.uniform(120, 450)), 2),
                "is_online": 1,
                "is_fraud_label": 1,
            })

    # Pattern B: High-amount outliers + midnight online
    outlier_idx = rng.choice(df.index, size=80, replace=False)
    df.loc[outlier_idx, "amount"] = np.round(rng.uniform(2800, 6500, size=80), 2)
    df.loc[outlier_idx, "is_online"] = 1
    df.loc[outlier_idx, "tx_timestamp"] = [
        datetime(2026, 10, int(d), int(h), 15, 0)
        for d, h in zip(rng.integers(1, 28, size=80), rng.integers(0, 4, size=80))
    ]
    df.loc[outlier_idx, "is_fraud_label"] = 1

    # Inject duplicate & invalid rows to test cleaning pipeline
    dups = df.iloc[:15].copy()
    bad_amt = df.iloc[15:20].copy()
    bad_amt["amount"] = -50.00

    full_df = pd.concat([df, pd.DataFrame(burst_rows), dups, bad_amt], ignore_index=True)
    full_df.to_csv("data/raw_transactions.csv", index=False)
    print(f"Generated {len(full_df)} raw rows at data/raw_transactions.csv")

if __name__ == "__main__":
    generate_synthetic_transactions()
