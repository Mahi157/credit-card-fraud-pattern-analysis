-- 03_velocity_queries.sql
-- Oracle SQL Window Functions for Velocity Checks & Fraud Rule Scoring

MERGE INTO fact_transactions tgt
USING (
    WITH base_metrics AS (
        SELECT
            transaction_id,
            customer_id,
            tx_timestamp,
            amount,
            is_online,
            AVG(amount) OVER (PARTITION BY customer_id) AS cust_avg_amt,
            STDDEV(amount) OVER (PARTITION BY customer_id) AS cust_std_amt,
            COUNT(*) OVER (PARTITION BY customer_id) AS cust_tx_cnt,
            -- Continuous 10-minute rolling window (handles midnight rollover accurately)
            COUNT(*) OVER (
                PARTITION BY customer_id
                ORDER BY tx_timestamp
                RANGE BETWEEN INTERVAL '10' MINUTE PRECEDING AND CURRENT ROW
            ) AS tx_count_10min
        FROM fact_transactions
    ),
    scored AS (
        SELECT
            transaction_id,
            CASE
                WHEN amount > GREATEST(
                    CASE WHEN cust_tx_cnt >= 5 AND cust_std_amt > 0
                         THEN cust_avg_amt + (3 * cust_std_amt)
                         ELSE 2500
                    END,
                    1500
                ) THEN 1 ELSE 0
            END AS r1_flag,
            CASE WHEN tx_count_10min >= 3 THEN 1 ELSE 0 END AS r2_flag,
            CASE
                WHEN EXTRACT(HOUR FROM tx_timestamp) BETWEEN 0 AND 4
                 AND is_online = 1
                 AND amount > 500
                THEN 1 ELSE 0
            END AS r3_flag
        FROM base_metrics
    )
    SELECT
        transaction_id,
        r1_flag,
        r2_flag,
        r3_flag,
        CASE WHEN (r1_flag = 1 OR r2_flag = 1 OR r3_flag = 1) THEN 1 ELSE 0 END AS overall_flag
    FROM scored
) src
ON (tgt.transaction_id = src.transaction_id)
WHEN MATCHED THEN UPDATE SET
    tgt.rule1_amount_flag   = src.r1_flag,
    tgt.rule2_velocity_flag = src.r2_flag,
    tgt.rule3_midnight_flag = src.r3_flag,
    tgt.is_flagged_overall  = src.overall_flag;

COMMIT;
