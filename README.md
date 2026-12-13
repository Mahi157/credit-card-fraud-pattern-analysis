# Credit Card Transaction and Fraud Pattern Analysis

**Domain:** Banking and Finance | **Project 7**  
**Tech Stack:** Python (`pandas`, `numpy`, `pytest`), Oracle SQL (Window Functions), Power BI

An end-to-end fraud surveillance and anomaly detection pipeline that cleans noisy credit card transaction logs, enforces three rule-based and rolling-window velocity checks, validates edge cases via automated unit tests, and visualizes alerts in an interactive **FRAUD SHIELD** Power BI dashboard.

- [Demo Video](demo/fraud_dashboard_demo.mp4)
- [Problem Statement & KPIs](docs/problem_statement_and_kpis.md)
- [Star-Schema Architecture](docs/er_star_schema.md)
- [Data Quality Report](docs/data_quality_report.md)
- [Insights Summary](docs/insights_summary.md)

---

## Verified Results

| Metric                              | Verified Sample Result                      |
| :---------------------------------- | :------------------------------------------ |
| **Total Transactions Analyzed**     | 10,000 (`data/scored.csv`)                  |
| **Flagged Suspicious Transactions** | 142                                         |
| **True Positives (Caught Fraud)**   | 140                                         |
| **Precision**                       | **98.59%**                                  |
| **Recall**                          | **70.00%**                                  |
| **Automated Unit Tests (`pytest`)** | 4 / 4 Passing (`tests/test_fraud_rules.py`) |

---

## Dashboard Overview

![FRAUD SHIELD Dashboard](powerbi/dashboard_overview.png)

The submitted report **`powerbi/Credit_Card_Fraud_Dashboard.pbix`** provides:

- **Executive KPI Cards:** Real-time tracking of total volume, flagged alerts, precision, and recall.
- **Rule & Channel Breakdowns:** Donut visuals isolating triggers across high-amount, velocity burst, and midnight rules, alongside online vs. in-store splits.
- **Merchant Category Exposure:** Horizontal bar comparisons of total flagged alerts against confirmed true positives.
- **Hourly Fraud & Midnight Spike Trend:** Smooth dual-line time-series analysis highlighting midnight boundary anomalies.
- **Interactive Slicers & Reset Action:** Instant filtering by merchant category, triggered rule, online flag, and hour of day with a single-click bookmark reset.

---

## Repository Structure

```text
credit-card-fraud-pattern-analysis/
├── data/
│   ├── raw.csv                         # Synthetic raw transaction logs with injected anomalies
│   └── scored.csv                      # Deduplicated dataset with rule flags & velocity counts
├── demo/
│   └── fraud_dashboard_demo.mp4        # Screen-recorded end-to-end project walkthrough
├── docs/
│   ├── data_quality_report.md          # Audit of duplicates, class imbalance & midnight edge cases
│   ├── er_star_schema.md               # Star-schema design & table relationships
│   ├── insights_summary.md             # Rule performance & fraud pattern findings
│   └── problem_statement_and_kpis.md   # Business scope & precision/recall definitions
├── powerbi/
│   ├── Credit_Card_Fraud_Dashboard.pbix # Interactive FRAUD SHIELD Power BI report
│   └── dashboard_overview.png          # High-resolution visual capture of the dashboard
├── python/
│   ├── fraud_pipeline.py               # Data cleaning, deduplication & 3-rule fraud scoring
│   ├── generate_sample_data.py         # Deterministic seed-based transaction generator
│   └── requirements.txt                # Python package dependencies
├── sql/
│   ├── 01_ddl_schema.sql               # Oracle star-schema DDL (tables & constraints)
│   ├── 02_load_and_clean.sql           # Staging load & duplicate transaction removal
│   ├── 03_velocity_queries.sql         # Rolling 10-minute window velocity & fraud flags
│   └── 04_reporting_views.sql          # Analytical views for BI integration
├── tests/
│   └── test_fraud_rules.py             # Automated pytest suite for rules & midnight rollovers
└── README.md                           # Project documentation & execution guide
```

---

## Detection Logic & Edge-Case Handling

1. **Rule 1 — High-Amount Outlier Flag (`rule1_amount_flag`):** Flags transactions exceeding high-value thresholds relative to normal spending patterns.
2. **Rule 2 — 10-Minute Rolling Velocity (`rule2_velocity_flag`):** Uses rolling time-window partitioning (`RANGE BETWEEN INTERVAL '10' MINUTE PRECEDING AND CURRENT ROW` in Oracle SQL and time-indexed rolling counts in Python) to flag cards executing $\ge 3$ transactions within 10 minutes.
3. **Rule 3 — Midnight Boundary Surveillance (`rule3_midnight_flag`):** Captures high-risk online transactions occurring across the `23:30 – 01:00` midnight date rollover without losing cross-day continuity.
4. **Deduplication & Imbalanced Class Handling:** Exact duplicate transaction IDs are quarantined prior to scoring, and model evaluation prioritizes precision and recall rather than raw accuracy due to severe class imbalance.

---

## How to Run

### 1. Python Pipeline & Unit Tests

```bash
python -m pip install -r python/requirements.txt
python python/generate_sample_data.py
python python/fraud_pipeline.py
python -m pytest
```

### 2. Oracle SQL Schema & Velocity Queries

Execute the scripts inside `sql/` sequentially in Oracle SQL\*Plus or SQLcl:

1. `@sql/01_ddl_schema.sql` — Creates star-schema tables (`DIM_CUSTOMER`, `DIM_MERCHANT`, `FACT_TRANSACTIONS`).
2. `@sql/02_load_and_clean.sql` — Loads staged records and removes duplicate transactions.
3. `@sql/03_velocity_queries.sql` — Computes rolling 10-minute card velocity and rule flags via analytic window functions.
4. `@sql/04_reporting_views.sql` — Builds aggregated reporting views for BI consumption.

### 3. Power BI Report

Open **`powerbi/Credit_Card_Fraud_Dashboard.pbix`** in Power BI Desktop to explore the interactive report.
