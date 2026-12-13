# Executive Insights Summary

## Key Findings (Sample Benchmark Run)
- **Rule Reconciliation:** Flagged transaction counts across Python (`pandas`) and Oracle SQL (`VW_FLAGGED_TRANSACTIONS`) match **100%**.
- **Rule Performance Breakdown:**
  - **Velocity Checks (Rule 2)** deliver the highest **Precision**, as rapid multi-transaction bursts within 10 minutes strongly correlate with automated card-testing attacks.
  - **Amount Outliers (Rule 1)** capture the highest dollar value of fraud losses prevented, though occasional legitimate travel/electronics purchases create false positives.
  - **Midnight High-Value Online Rule (Rule 3)** isolates anomalous off-hour cross-border spend.
- **Business Recommendation:** Combining Rule 2 (Velocity) with secondary step-up authentication (OTP) for Rule 1 triggers reduces customer friction while capturing the majority of fraudulent dollar exposure.
