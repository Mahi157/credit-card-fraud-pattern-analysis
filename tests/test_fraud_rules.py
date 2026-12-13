import pandas as pd
from datetime import datetime
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../python")))
from fraud_pipeline import clean_transactions, apply_fraud_rules, evaluate_performance


def test_duplicate_and_negative_removal():
    df = pd.DataFrame([
        {"transaction_id": "T1", "customer_id": "C1", "merchant_id": "M1", "tx_timestamp": "2026-10-01 10:00:00", "amount": 100.0, "is_online": 0, "is_fraud_label": 0},
        {"transaction_id": "T1_DUP", "customer_id": "C1", "merchant_id": "M1", "tx_timestamp": "2026-10-01 10:00:00", "amount": 100.0, "is_online": 0, "is_fraud_label": 0},
        {"transaction_id": "T2_NEG", "customer_id": "C1", "merchant_id": "M1", "tx_timestamp": "2026-10-01 10:05:00", "amount": -25.0, "is_online": 0, "is_fraud_label": 0},
    ])
    cleaned, audit = clean_transactions(df)
    assert len(cleaned) == 1
    assert audit["duplicates_removed"] == 1
    assert audit["non_positive_amount_dropped"] == 1


def test_midnight_velocity_boundary():
    # 3 transactions spanning 23:57 to 00:03 (within 6 minutes across midnight)
    df = pd.DataFrame([
        {"transaction_id": "T1", "customer_id": "C1", "merchant_id": "M1", "tx_timestamp": datetime(2026, 10, 10, 23, 57, 0), "amount": 50.0, "is_online": 1, "is_fraud_label": 1},
        {"transaction_id": "T2", "customer_id": "C1", "merchant_id": "M2", "tx_timestamp": datetime(2026, 10, 11, 0, 1, 0), "amount": 60.0, "is_online": 1, "is_fraud_label": 1},
        {"transaction_id": "T3", "customer_id": "C1", "merchant_id": "M3", "tx_timestamp": datetime(2026, 10, 11, 0, 3, 0), "amount": 70.0, "is_online": 1, "is_fraud_label": 1},
    ])
    scored = apply_fraud_rules(df)
    assert scored.loc[scored["transaction_id"] == "T3", "rule2_velocity_flag"].iloc[0] == 1


def test_midnight_high_value_online_rule():
    df = pd.DataFrame([
        {"transaction_id": "T1", "customer_id": "C2", "merchant_id": "M1", "tx_timestamp": datetime(2026, 10, 11, 2, 15, 0), "amount": 750.0, "is_online": 1, "is_fraud_label": 1},
        {"transaction_id": "T2", "customer_id": "C2", "merchant_id": "M1", "tx_timestamp": datetime(2026, 10, 11, 14, 15, 0), "amount": 750.0, "is_online": 1, "is_fraud_label": 0},
    ])
    scored = apply_fraud_rules(df)
    assert scored.loc[scored["transaction_id"] == "T1", "rule3_midnight_flag"].iloc[0] == 1
    assert scored.loc[scored["transaction_id"] == "T2", "rule3_midnight_flag"].iloc[0] == 0


def test_precision_recall_calculation():
    df = pd.DataFrame([
        {"is_fraud_label": 1, "is_flagged_overall": 1},  # TP
        {"is_fraud_label": 0, "is_flagged_overall": 1},  # FP
        {"is_fraud_label": 1, "is_flagged_overall": 0},  # FN
        {"is_fraud_label": 0, "is_flagged_overall": 0},  # TN
    ])
    metrics = evaluate_performance(df)
    assert metrics["precision"] == 0.5
    assert metrics["recall"] == 0.5
