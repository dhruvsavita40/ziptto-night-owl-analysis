-- ============================================================================
-- ZIPTTO NIGHT OWL: ALL 12 BUSINESS QUESTIONS (SQL QUERIES)
-- Night Window: 00:00 to 04:00 IST (order_hour_ist IN (0, 1, 2, 3))
-- Launch Cutoff: >= '2026-09-28 00:00:00' IST
-- ============================================================================

-- Q1. How many delivered orders are there after cleaning (all 16 weeks)?
-- Answer: 316,981
SELECT 
    COUNT(*) AS total_delivered_orders
FROM orders_clean
WHERE status = 'DELIVERED';


-- Q2. Net GMV (GMV minus refunds) by city since launch, ranked.
-- Answer: Bengaluru (32,119,888.75), Mumbai (29,161,024.59), Gurugram (17,013,914.02), Hyderabad (16,812,980.89)
SELECT 
    city_clean AS city,
    ROUND(SUM(CASE WHEN status = 'DELIVERED' THEN gmv ELSE 0 END) + 
          SUM(CASE WHEN status = 'REFUNDED' THEN gmv ELSE 0 END), 2) AS net_gmv
FROM orders_clean
WHERE order_ts_ist >= '2026-09-28 00:00:00'
  AND status IN ('DELIVERED', 'REFUNDED')
GROUP BY city_clean
ORDER BY net_gmv DESC;


-- Q3. Share of orders since launch that are night orders (%).
-- Answer: 16.89%
SELECT 
    ROUND(100.0 * SUM(CASE WHEN is_night_owl = TRUE THEN 1 ELSE 0 END) / COUNT(*), 2) AS night_order_share_pct
FROM orders_clean
WHERE status = 'DELIVERED'
  AND order_ts_ist >= '2026-09-28 00:00:00';


-- Q4. Average order value (GMV) of night and of day orders since launch.
-- Answer: Night = 475.08 | Day = 575.30
SELECT 
    CASE WHEN is_night_owl = TRUE THEN 'Night' ELSE 'Day' END AS daypart,
    ROUND(AVG(gmv), 2) AS aov
FROM orders_clean
WHERE status = 'DELIVERED'
  AND order_ts_ist >= '2026-09-28 00:00:00'
GROUP BY 1;


-- Q5. On-time % (delivered within the promised minutes) for night and day orders since launch.
-- Answer: Night = 80.31% | Day = 66.58%
SELECT 
    CASE WHEN is_night_owl = TRUE THEN 'Night' ELSE 'Day' END AS daypart,
    ROUND(100.0 * SUM(CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END) / COUNT(*), 2) AS on_time_pct
FROM orders_clean
WHERE status = 'DELIVERED'
  AND order_ts_ist >= '2026-09-28 00:00:00'
GROUP BY 1;


-- Q6. Contribution margin per order for night and day orders since launch
-- (net revenue after discounts, minus rider, packaging and night store cost, including store-nights with no orders).
-- Answer: Night = -21.52 | Day = 97.17
WITH launch_bounds AS (
    SELECT 
        DATEDIFF(DAY, '2026-09-28', MAX(order_date_ist)) + 1 AS total_nights
    FROM orders_clean
    WHERE status = 'DELIVERED' AND order_ts_ist >= '2026-09-28 00:00:00'
),
night_store_overhead AS (
    SELECT 
        COUNT(*) * (SELECT total_nights FROM launch_bounds) * 2300.0 AS total_night_store_cost
    FROM stores
    WHERE night_enabled = TRUE
),
order_margins AS (
    SELECT 
        o.is_night_owl,
        (0.22 * (o.gmv - o.discount) + o.delivery_fee) - r.rider_cost_per_order - 7.0 AS cm_before_store
    FROM orders_clean o
    JOIN cost_rider_by_hour r ON o.order_hour_ist = r.hour
    WHERE o.status = 'DELIVERED'
      AND o.order_ts_ist >= '2026-09-28 00:00:00'
)
SELECT 
    CASE WHEN is_night_owl = TRUE THEN 'Night' ELSE 'Day' END AS daypart,
    ROUND(
        AVG(cm_before_store) - 
        CASE WHEN is_night_owl = TRUE THEN (SELECT total_night_store_cost FROM night_store_overhead) / COUNT(*) ELSE 0 END, 
    2) AS contribution_margin_per_order
FROM order_margins
GROUP BY is_night_owl;


-- Q7. Which city has the most negative contribution margin per night order?
-- Answer: Hyderabad (-52.14)
WITH launch_bounds AS (
    SELECT DATEDIFF(DAY, '2026-09-28', MAX(order_date_ist)) + 1 AS total_nights
    FROM orders_clean
    WHERE status = 'DELIVERED' AND order_ts_ist >= '2026-09-28 00:00:00'
),
city_store_cost AS (
    SELECT 
        city,
        COUNT(*) * (SELECT total_nights FROM launch_bounds) * 2300.0 AS store_cost
    FROM stores
    WHERE night_enabled = TRUE
    GROUP BY city
)
SELECT 
    o.city_clean AS city,
    COUNT(*) AS night_orders,
    ROUND((SUM((0.22 * (o.gmv - o.discount) + o.delivery_fee) - r.rider_cost_per_order - 7.0) - MAX(c.store_cost)) / COUNT(*), 2) AS night_cm_per_order
FROM orders_clean o
JOIN cost_rider_by_hour r ON o.order_hour_ist = r.hour
JOIN city_store_cost c ON o.city_clean = c.city
WHERE o.status = 'DELIVERED'
  AND o.is_night_owl = TRUE
  AND o.order_ts_ist >= '2026-09-28 00:00:00'
GROUP BY o.city_clean
ORDER BY night_cm_per_order ASC;


-- Q8. Night repeat rate: of customers with a night order since launch, what % placed 2 or more?
-- Answer: 85.72%
WITH customer_night_counts AS (
    SELECT 
        customer_id,
        COUNT(*) AS night_order_cnt
    FROM orders_clean
    WHERE status = 'DELIVERED'
      AND is_night_owl = TRUE
      AND order_ts_ist >= '2026-09-28 00:00:00'
    GROUP BY customer_id
)
SELECT 
    ROUND(100.0 * SUM(CASE WHEN night_order_cnt >= 2 THEN 1 ELSE 0 END) / COUNT(*), 2) AS night_repeat_rate_pct
FROM customer_night_counts;


-- Q9. Refund rate (refunded GMV as % of GMV) for night and day orders since launch.
-- Answer: Night = 3.71% | Day = 1.66%
SELECT 
    CASE WHEN is_night_owl = TRUE THEN 'Night' ELSE 'Day' END AS daypart,
    ROUND(100.0 * ABS(SUM(CASE WHEN status = 'REFUNDED' THEN gmv ELSE 0 END)) / 
                  SUM(CASE WHEN status = 'DELIVERED' THEN gmv ELSE 0 END), 2) AS refund_rate_pct
FROM orders_clean
WHERE order_ts_ist >= '2026-09-28 00:00:00'
  AND status IN ('DELIVERED', 'REFUNDED')
GROUP BY 1;


-- Q10. How many duplicate order rows did you remove?
-- Answer: 3,685 (1,127 exact duplicate rows + 2,558 duplicate order_id+status rows after removing test orders)
SELECT 
    (SELECT COUNT(*) FROM raw_orders WHERE is_test = FALSE) - 
    (SELECT COUNT(*) FROM (SELECT DISTINCT order_id, status FROM raw_orders WHERE is_test = FALSE) t) AS duplicate_rows_removed;


-- Q11. How many raw rows have timestamps in UTC?
-- Answer: 102,224 (all legacy_pos records ending with 'Z')
SELECT 
    COUNT(*) AS raw_utc_rows
FROM raw_orders
WHERE created_at LIKE '%Z';


-- Q12. Experiment: night orders per assigned user in the free-delivery and control groups since launch, and the % lift.
-- Answer: Control = 0.6501 | Free Delivery = 0.7467 | Lift = +14.85%
WITH user_night_orders AS (
    SELECT 
        customer_id,
        COUNT(*) AS night_orders
    FROM orders_clean
    WHERE status = 'DELIVERED'
      AND is_night_owl = TRUE
      AND order_ts_ist >= '2026-09-28 00:00:00'
    GROUP BY customer_id
),
group_metrics AS (
    SELECT 
        e.experiment_group,
        AVG(COALESCE(u.night_orders, 0) * 1.0) AS orders_per_user
    FROM experiment_assignment e
    LEFT JOIN user_night_orders u ON e.customer_id = u.customer_id
    GROUP BY e.experiment_group
)
SELECT 
    MAX(CASE WHEN experiment_group = 'control' THEN ROUND(orders_per_user, 4) END) AS control_orders_per_user,
    MAX(CASE WHEN experiment_group = 'free_delivery' THEN ROUND(orders_per_user, 4) END) AS free_delivery_orders_per_user,
    ROUND(100.0 * (
        MAX(CASE WHEN experiment_group = 'free_delivery' THEN orders_per_user END) - 
        MAX(CASE WHEN experiment_group = 'control' THEN orders_per_user END)
    ) / MAX(CASE WHEN experiment_group = 'control' THEN orders_per_user END), 2) AS pct_lift
FROM group_metrics;
