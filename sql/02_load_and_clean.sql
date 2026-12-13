-- 02_load_and_clean.sql
-- Staging table deduplication and dimension population

CREATE TABLE stg_transactions (
    transaction_id    VARCHAR2(30),
    customer_id       VARCHAR2(20),
    merchant_id       VARCHAR2(20),
    merchant_category VARCHAR2(50),
    tx_timestamp      TIMESTAMP,
    amount            NUMBER(12, 2),
    is_online         NUMBER(1),
    is_fraud_label    NUMBER(1)
);

-- Populate Dimensions from Staging
INSERT INTO dim_customer (customer_id)
SELECT DISTINCT customer_id
FROM stg_transactions s
WHERE s.customer_id IS NOT NULL
  AND NOT EXISTS (SELECT 1 FROM dim_customer d WHERE d.customer_id = s.customer_id);

INSERT INTO dim_merchant (merchant_id, merchant_category)
SELECT DISTINCT merchant_id, merchant_category
FROM stg_transactions s
WHERE s.merchant_id IS NOT NULL
  AND NOT EXISTS (SELECT 1 FROM dim_merchant m WHERE m.merchant_id = s.merchant_id);

-- Insert Deduplicated Valid Transactions into Fact Table
INSERT INTO fact_transactions (
    transaction_id, customer_id, merchant_id, tx_timestamp, amount, is_online, is_fraud_label
)
SELECT
    transaction_id, customer_id, merchant_id, tx_timestamp, amount, is_online, is_fraud_label
FROM (
    SELECT
        s.*,
        ROW_NUMBER() OVER (
            PARTITION BY customer_id, merchant_id, tx_timestamp, amount
            ORDER BY transaction_id
        ) AS rn
    FROM stg_transactions s
    WHERE amount > 0
      AND tx_timestamp IS NOT NULL
)
WHERE rn = 1;

COMMIT;
