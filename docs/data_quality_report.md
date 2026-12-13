# Data-Quality & Edge-Case Report

## Edge Cases Handled
1. **Duplicate Transactions:**
   - *Issue:* Network retries often emit identical `(customer_id, merchant_id, amount, tx_timestamp)` records within seconds.
   - *Resolution:* Exact duplicate rows are dropped in Python (`drop_duplicates`) and prevented in Oracle via unique constraints/staging deduplication before counting velocity bursts.
2. **Midnight Time Boundary Edge Cases (`23:55` to `00:04`):**
   - *Issue:* Grouping velocity checks by `DATE` or `EXTRACT(HOUR)` resets counters at midnight, missing rapid bursts spanning 11:58 PM to 12:03 AM.
   - *Resolution:* Both Python (`rolling('10min')`) and Oracle SQL (`RANGE BETWEEN INTERVAL '10' MINUTE PRECEDING AND CURRENT ROW`) operate on continuous `TIMESTAMP` values rather than calendar dates.
3. **Class Imbalance (~1.5% - 2.0% Fraud Rate):**
   - *Issue:* Standard accuracy metrics are misleading (predicting "no fraud" gives 98% accuracy).
   - *Resolution:* Pipeline explicitly tracks **Precision**, **Recall**, and confusion matrix counts (`TP`, `FP`, `FN`, `TN`) across tools.
4. **Negative or Zero Amounts:**
   - *Issue:* Authorization reversals or corrupted rows with `amount <= 0`.
   - *Resolution:* Quarantined during Python cleaning and logged in the data-quality audit summary.
