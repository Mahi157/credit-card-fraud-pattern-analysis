import os
import pandas as pd
import numpy as np


def clean_transactions(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Deduplicate, remove invalid amounts, and standardize timestamps."""
    initial_rows = len(df)
    df = df.copy()
    df["tx_timestamp"] = pd.to_datetime(df["tx_timestamp"], errors="coerce")

    null_ts = int(df["tx_timestamp"].isna().sum())
    df = df.dropna(subset=["tx_timestamp", "customer_id", "amount"])

    invalid_amt = int((df["amount"] <= 0).sum())
    df = df[df["amount"] > 0]

    before_dedup = len(df)
    df = df.drop_duplicates(subset=["customer_id", "merchant_id", "tx_timestamp", "amount"])
    duplicates_removed = before_dedup - len(df)

    df = df.sort_values(["customer_id", "tx_timestamp", "transaction_id"]).reset_index(drop=True)

    audit = {
        "initial_rows": initial_rows,
        "null_timestamp_dropped": null_ts,
        "non_positive_amount_dropped": invalid_amt,
        "duplicates_removed": duplicates_removed,
        "clean_rows": len(df),
    }
    return df, audit


def apply_fraud_rules(df: pd.DataFrame) -> pd.DataFrame:
    """Apply 3 rule-based fraud flags including rolling 10-minute velocity."""
    df = df.sort_values(["customer_id", "tx_timestamp", "transaction_id"]).copy()

    # Rule 1: Customer-level Z-score outlier (amount > mean + 3*std, fallback > 2500)
    stats = df.groupby("customer_id")["amount"].agg(["mean", "std", "count"]).reset_index()
    df = df.merge(stats, on="customer_id", how="left")
    threshold = np.where(
        (df["count"] >= 5) & (df["std"] > 0),
        df["mean"] + 3 * df["std"],
        2500.0,
    )
    df["rule1_amount_flag"] = (df["amount"] > np.maximum(threshold, 1500.0)).astype(int)

    # Rule 2: Velocity check (>= 3 transactions within rolling 10 minutes per customer)
    df = df.set_index("tx_timestamp")
    rolling_counts = (
        df.groupby("customer_id")["amount"]
        .rolling("10min")
        .count()
        .reset_index(level=0, drop=True)
    )
    df["tx_count_10min"] = rolling_counts.values
    df = df.reset_index()
    df["rule2_velocity_flag"] = (df["tx_count_10min"] >= 3).astype(int)

    # Rule 3: Midnight high-value online spend (00:00 - 04:59 and amount > 500)
    hour = df["tx_timestamp"].dt.hour
    df["rule3_midnight_flag"] = (
        (hour >= 0) & (hour <= 4) & (df["is_online"] == 1) & (df["amount"] > 500.0)
    ).astype(int)

    df["is_flagged_overall"] = (
        (df["rule1_amount_flag"] == 1)
        | (df["rule2_velocity_flag"] == 1)
        | (df["rule3_midnight_flag"] == 1)
    ).astype(int)

    return df.drop(columns=["mean", "std", "count"])


def evaluate_performance(df: pd.DataFrame) -> dict:
    """Compute TP, FP, FN, Precision, and Recall against is_fraud_label."""
    y_true = df["is_fraud_label"].astype(int)
    y_pred = df["is_flagged_overall"].astype(int)

    tp = int(((y_true == 1) & (y_pred == 1)).sum())
    fp = int(((y_true == 0) & (y_pred == 1)).sum())
    fn = int(((y_true == 1) & (y_pred == 0)).sum())
    tn = int(((y_true == 0) & (y_pred == 0)).sum())

    precision = round(tp / (tp + fp), 4) if (tp + fp) > 0 else 0.0
    recall = round(tp / (tp + fn), 4) if (tp + fn) > 0 else 0.0

    return {
        "total_transactions": len(df),
        "labeled_fraud_count": int(y_true.sum()),
        "flagged_count": int(y_pred.sum()),
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "true_negatives": tn,
        "precision": precision,
        "recall": recall,
    }


def main():
    os.makedirs("data", exist_ok=True)
    raw = pd.read_csv("data/raw_transactions.csv")
    clean_df, audit = clean_transactions(raw)
    scored_df = apply_fraud_rules(clean_df)
    metrics = evaluate_performance(scored_df)

    scored_df.to_csv("data/scored_transactions.csv", index=False)
    print("Data Quality Audit:", audit)
    print("Fraud Detection Metrics:", metrics)


if __name__ == "__main__":
    main()
