-- 01_ddl_schema.sql
-- Oracle Database Star Schema for Credit Card Fraud Analysis

CREATE TABLE dim_customer (
    customer_id   VARCHAR2(20) PRIMARY KEY,
    card_tier     VARCHAR2(20) DEFAULT 'STANDARD',
    home_country  VARCHAR2(50) DEFAULT 'US',
    credit_limit  NUMBER(12, 2) DEFAULT 10000.00
);

CREATE TABLE dim_merchant (
    merchant_id       VARCHAR2(20) PRIMARY KEY,
    merchant_category VARCHAR2(50),
    merchant_country  VARCHAR2(50) DEFAULT 'US',
    risk_level        VARCHAR2(20) DEFAULT 'LOW'
);

CREATE TABLE fact_transactions (
    transaction_id      VARCHAR2(30) PRIMARY KEY,
    customer_id         VARCHAR2(20) NOT NULL REFERENCES dim_customer(customer_id),
    merchant_id         VARCHAR2(20) NOT NULL REFERENCES dim_merchant(merchant_id),
    tx_timestamp        TIMESTAMP NOT NULL,
    amount              NUMBER(12, 2) NOT NULL CHECK (amount > 0),
    is_online           NUMBER(1) DEFAULT 0 CHECK (is_online IN (0, 1)),
    is_fraud_label      NUMBER(1) DEFAULT 0 CHECK (is_fraud_label IN (0, 1)),
    rule1_amount_flag   NUMBER(1) DEFAULT 0,
    rule2_velocity_flag NUMBER(1) DEFAULT 0,
    rule3_midnight_flag NUMBER(1) DEFAULT 0,
    is_flagged_overall  NUMBER(1) DEFAULT 0
);

CREATE INDEX idx_fact_tx_cust_time ON fact_transactions (customer_id, tx_timestamp);
