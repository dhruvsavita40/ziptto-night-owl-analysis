# M7: Generative AI Judgment, Verification & Error Audit Log

## 1. Where Generative AI Accelerated Execution
- **Boilerplate Data Engineering:** Generated Python/Pandas scripts to standardize city aliases (Bangalore -> Bengaluru, Gurgaon -> Gurugram), deduplicate order_id rows, and isolate internal test orders.
- **SQL & DAX Translation:** Assisted in translating business logic into DuckDB SQL queries for the 12 core questions and self-contained DAX measures for the 4-page Power BI dashboard.
- **Executive Synthesis:** Structured the 1-page CFO Memorandum around quantitative trade-offs (order frequency lift vs. contribution margin dilution).

## 2. How Outputs Were Independently Verified
- **Row-Count Audit Reconciliation:** Cross-checked row counts before and after every cleaning stage (340,249 raw rows -> 917 test orders removed -> 3,685 duplicates removed -> 316,981 delivered orders across 16 weeks).
- **Cross-Tool Triangulation:** Verified Python/Pandas totals against SQL outputs and Power BI KPI cards across Net GMV, AOV, and On-Time %.
- **Statistical & Domain Validation:** Checked Sample Ratio Mismatch (SRM p = 0.3389) via Chi-Square test and used Welch's t-test (equal_var=False) for skewed order and margin metrics.

## 3. Specific AI Mistake Caught and Corrected
- **The Error:** During initial unit economics modeling and DAX measure generation, AI calculated night store fixed costs (Rs. 2,300/store/night) by multiplying only store-nights that received orders, omitting zero-order store-nights for night-enabled stores.
- **How It Was Caught:** Reviewing cost_sheet.json notes ("Night store cost applies to night-enabled stores for every night (00:00-04:00 IST) since launch") revealed that fixed overhead accrues every calendar night regardless of order volume.
- **The Fix:** Updated the fixed-cost denominator to Count(night_enabled stores) * Total nights since launch * Rs. 2,300, accurately exposing the -Rs. 35.73/order net loss on Night Owl orders.
