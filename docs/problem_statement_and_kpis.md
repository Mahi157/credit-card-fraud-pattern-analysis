# Problem Statement & KPI Definitions

## Problem Statement
Financial institutions face severe losses from unauthorized credit card transactions, while aggressive automated blocks frustrate legitimate cardholders. Because fraud represents a tiny fraction of total volume (highly imbalanced classes), simple threshold alerts produce excessive false positives. This project builds a reproducible cleaning, SQL velocity-checking, and rule-based detection pipeline to flag suspicious transactions and evaluate rule effectiveness against ground-truth fraud labels.

## Core KPIs & Formulas
1. **Total Transaction Volume & Amount:** Count and USD sum of valid, deduplicated transactions.
2. **Actual Fraud Rate (%):** `(Total Labeled Fraud Transactions / Total Transactions) * 100`
3. **Flagged Transaction Rate (%):** `(Total Rule-Flagged Transactions / Total Transactions) * 100`
4. **Precision:** `True Positives (TP) / (True Positives (TP) + False Positives (FP))` — measures how accurate our fraud flags are.
5. **Recall (Sensitivity):** `True Positives (TP) / (True Positives (TP) + False Negatives (FN))` — measures what percentage of actual fraud our rules catch.
6. **F1-Score:** `2 * (Precision * Recall) / (Precision + Recall)`

## Fraud Detection Rules Implemented
- **Rule 1 (High-Amount Outlier):** Transaction amount exceeds `mean + 3 * std_dev` for that cardholder's historical spend (or > $2,500 fallback for new cards).
- **Rule 2 (Velocity Burst):** 3 or more transactions on the same card within a rolling **10-minute window** (including across midnight boundaries).
- **Rule 3 (High-Risk Midnight International/Online Spend):** Transaction occurs between `00:00` and `04:59` UTC with `is_online = 1` and amount > $500.
