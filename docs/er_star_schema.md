# ER & Star-Schema Architecture

## Star Schema Design (Oracle Database)

```
+-----------------------+       +-----------------------------------+       +-----------------------+
|     DIM_CUSTOMER      |       |         FACT_TRANSACTIONS         |       |     DIM_MERCHANT      |
+-----------------------+       +-----------------------------------+       +-----------------------+
| PK customer_id        |<------| FK customer_id                    |------>| PK merchant_id        |
|    card_tier          |       | PK transaction_id                 |       |    merchant_category  |
|    home_country       |       | FK merchant_id                    |       |    merchant_country   |
|    credit_limit       |       |    tx_timestamp (TIMESTAMP)       |       |    risk_level         |
+-----------------------+       |    amount (NUMBER(12,2))          |       +-----------------------+
                                |    is_online (NUMBER(1))          |
                                |    is_fraud_label (NUMBER(1))     |
                                |    rule1_amount_flag (NUMBER(1))  |
                                |    rule2_velocity_flag (NUMBER(1))|
                                |    rule3_midnight_flag (NUMBER(1))|
                                |    is_flagged_overall (NUMBER(1)) |
                                +-----------------------------------+
```

## Design Rationale
- **Fact Table (`FACT_TRANSACTIONS`):** Stores atomic transaction events at the lowest grain, preserving exact `TIMESTAMP` precision for rolling window velocity checks.
- **Dimension Tables (`DIM_CUSTOMER`, `DIM_MERCHANT`):** Enable fast slicing in Power BI by card tier, merchant category, and geographic risk without bloating the fact table.
