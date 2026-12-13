-- 04_reporting_views.sql
-- Views for Power BI Dashboard and Precision/Recall Reconciliation

CREATE OR REPLACE VIEW vw_fraud_model_metrics AS
SELECT
    COUNT(*) AS total_transactions,
    SUM(is_fraud_label) AS labeled_fraud_count,
    SUM(is_flagged_overall) AS flagged_count,
    SUM(CASE WHEN is_fraud_label = 1 AND is_flagged_overall = 1 THEN 1 ELSE 0 END) AS true_positives,
    SUM(CASE WHEN is_fraud_label = 0 AND is_flagged_overall = 1 THEN 1 ELSE 0 END) AS false_positives,
    SUM(CASE WHEN is_fraud_label = 1 AND is_flagged_overall = 0 THEN 1 ELSE 0 END) AS false_negatives,
    ROUND(
        SUM(CASE WHEN is_fraud_label = 1 AND is_flagged_overall = 1 THEN 1 ELSE 0 END) /
        NULLIF(SUM(is_flagged_overall), 0),
        4
    ) AS precision_score,
    ROUND(
        SUM(CASE WHEN is_fraud_label = 1 AND is_flagged_overall = 1 THEN 1 ELSE 0 END) /
        NULLIF(SUM(is_fraud_label), 0),
        4
    ) AS recall_score
FROM fact_transactions;

CREATE OR REPLACE VIEW vw_flagged_transactions AS
SELECT
    f.transaction_id,
    f.customer_id,
    c.card_tier,
    f.merchant_id,
    m.merchant_category,
    f.tx_timestamp,
    EXTRACT(HOUR FROM f.tx_timestamp) AS tx_hour,
    f.amount,
    f.is_online,
    f.is_fraud_label,
    f.rule1_amount_flag,
    f.rule2_velocity_flag,
    f.rule3_midnight_flag,
    f.is_flagged_overall
FROM fact_transactions f
JOIN dim_customer c ON f.customer_id = c.customer_id
JOIN dim_merchant m ON f.merchant_id = m.merchant_id;
