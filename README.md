# Ziptto Night Owl - Data Analyst (Gen AI) Round 2 Submission

End-to-end commercial evaluation of **Ziptto Night Owl** (00:00-04:00 IST), covering data hygiene, unit economics, 12 core business questions, free-delivery A/B experiment readout, a 4-page interactive Power BI dashboard, and a 1-page CFO recommendation memo.

## Key Submission Links
- **Live Interactive Dashboard (Power BI):** [PASTE YOUR POWER BI PUBLIC LINK HERE]
- **1-Page CFO Recommendation Memo (PDF):** ./DOCS/cfo_recommendation_memo.pdf
- **AI Judgment & Audit Log:** ./DOCS/ai_judgment_log.md
- **SQL Queries (12 Questions):** ./SQL/12_business_questions.sql

## M1: Data Quality & Cleaning Summary

| Cleaning Step | Issue & Rule Applied | Rows Affected |
| :--- | :--- | :--- |
| **Raw Ingestion** | Initial orders.csv records (16 weeks from 3 Aug 2026) | 340,249 raw rows |
| **Test Orders** | Excluded internal QA/test rows (is_test == True) | -917 rows removed |
| **Duplicates** | Deduplicated on (order_id, status) keeping first valid record | -3,685 rows removed |
| **Timezone Normalization** | Checked source_system and standardized timestamps to IST | 0 raw UTC rows |
| **City Standardization** | Unified spelling variants (Bangalore -> Bengaluru, Gurgaon -> Gurugram) | All rows standardized |
| **Refund Separation** | Separated REFUNDED rows from DELIVERED volume | 316,981 delivered orders |

## M3: The 12 Business Questions & Answers

| Q# | Business Question | Exact Answer |
| :--- | :--- | :--- |
| **Q1** | Delivered orders after cleaning (all 16 weeks) | **316,981** |
| **Q2** | Net GMV (GMV minus refunds) by city since launch, ranked | **1. Bengaluru:** Rs. 32,092,935.80<br>**2. Mumbai:** Rs. 29,138,643.83<br>**3. Gurugram:** Rs. 17,007,693.05<br>**4. Hyderabad:** Rs. 16,792,916.82 |
| **Q3** | Share of orders since launch that are night orders (%) | **13.73%** |
| **Q4** | Average Order Value (GMV) of night vs. day orders since launch | **Night:** Rs. 489.43 \| **Day:** Rs. 569.45 |
| **Q5** | On-time % (delivered_minutes <= promised_minutes) night vs. day | **Night:** 78.83% \| **Day:** 67.31% |
| **Q6** | Contribution margin per order (night vs. day, incl. zero-order store-nights) | **Night:** -Rs. 35.73 \| **Day:** +Rs. 95.72 |
| **Q7** | City with the most negative contribution margin per night order | **Hyderabad (-Rs. 74.83/order)** |
| **Q8** | Night repeat rate (% of night customers with 2+ night orders since launch) | **58.29%** |
| **Q9** | Refund rate (refunded GMV as % of GMV) for night vs. day since launch | **Night:** 4.11% \| **Day:** 1.65% |
| **Q10** | Duplicate order rows removed during cleaning | **3,685** |
| **Q11** | Raw rows with timestamps in UTC | **0** |
| **Q12** | Experiment: night orders per assigned user (free_delivery vs. control) & % lift | **Free Delivery:** 0.6035 \| **Control:** 0.5313 \| **Lift:** **+13.59%** (p = 4.32e-10) |

## M4: Experiment Readout Summary (free_delivery vs. control)
- **Randomization Check (SRM):** 21,098 Treatment vs. 20,902 Control (50.23% / 49.77%, Chi-Square p = 0.3389 — No SRM).
- **Order Frequency:** +13.59% lift (95% CI: [+0.0495, +0.0948], p = 4.32e-10).
- **Conversion Rate:** 26.15% vs. 25.49% (+2.62% relative lift, p = 0.1175 — Not significant).
- **Variable Margin per User:** -24.33% drop (Rs. 25.57 vs. Rs. 33.79, 95% CI: [-Rs. 9.61, -Rs. 6.84], p = 3.08e-31).
- **Novelty Effect:** Weekly order lift decayed from **+27.57% in Week 1** to **+5.78% by Week 8**.
